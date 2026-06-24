import asyncio
import os
import time
from fastapi import APIRouter, Depends, UploadFile, Body, Form, File
from pydantic import BaseModel
from sqlalchemy.orm import Session
from datetime import datetime
from tempfile import SpooledTemporaryFile
from .ollama_used import UnifiedChatter
from ..core import get_current_user
from ..models import schemas
from ..orm.database import get_db
from ..orm import write_event, write_result, get_record_by_location, get_chat_record, get_all_chat_id, get_result, create_new_session, create_new_chat_records
from ..config import Settings
from ..net.predict import TonguePredictor
from ..config import settings

router_tongue_analysis = APIRouter()

# Legacy feature map (kept for backward compatibility with old DB records)
feature_map = {
    "Color of the tongue": {
        0: "Pale white tongue",
        1: "Light red tongue",
        2: "Red tongue",
        3: "Crimson tongue",
        4: "Bluish-purple tongue"
    },
    "Color of the tongue coating": {
        0: "White coating",
        1: "Yellow tongue coating",
        2: "Gray-black tongue coating"
    },
    "Thickness of the tongue": {
        0: "Thin",
        1: "Thick"
    },
    "Decay and putrefaction of the tongue": {
        0: "Putrefaction",
        1: "decay"
    }
}

def format_tongue_features(tongue_color,
                           coating_color,
                           tongue_thickness,
                           rot_greasy):
    """Legacy formatter for old integer features (backward compat)."""
    try:
        features = [
            f"Color of the tongue: {feature_map['Color of the tongue'][tongue_color]}",
            f"Color of the tongue coating: {feature_map['Color of the tongue coating'][coating_color]}",
            f"Thickness of the tongue: {feature_map['Thickness of the tongue'][tongue_thickness]}",
            f"Decay and putrefaction of the tongue: {feature_map['Decay and putrefaction of the tongue'][rot_greasy]}"
        ]
        return "，".join(features)
    except KeyError as e:
        return "Feature extraction returned unknown values."


class UserInput(BaseModel):
    input: str

@router_tongue_analysis.post('/session/{sessionId}')
async def upload(sessionId: int,
                 user_input: UserInput,
                 user: schemas.UserBase = Depends(get_current_user),
                 db: Session = Depends(get_db),
                 ):
    if not user:
        return schemas.BaseModel(
            code=101,
            message="can not find user",
            data=None
        )
    else:
        bot = UnifiedChatter(
            system_prompt=settings.SYSTEM_PROMPT
        )
        create_new_chat_records(db=db, content=user_input.input, session_id=sessionId, role=1)
        return bot.chat_stream_add(user.id, db, sessionId)


class inputPicture(BaseModel):
    file_data: UploadFile
    user_input: str
    name: str

@router_tongue_analysis.post('/session')
async def upload(file_data: UploadFile = File(...),
                user_input: str = Form(...),
                name: str = Form(...),
                 user: schemas.UserBase = Depends(get_current_user),
                 db: Session = Depends(get_db)
                 ):
    if not user:
        return schemas.BaseModel(
            code=101,
            message="can not find user",
            data=None
        )

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    file_extension = os.path.splitext(file_data.filename)[1]
    filename = f"{timestamp}{file_extension}"
    file_location = f"{Settings.IMG_PATH}/{filename}"
    with open(file_location, "wb") as f:
        contents = await file_data.read()
        f.write(contents)
    f.close()

    img_db_path = f"{Settings.IMG_DB_PATH}/{filename}"
    code = write_event(user_id=user.id, img_src=img_db_path, state=0, db=db)

    if code == 0:
        record = get_record_by_location(img_db_path, db=db)

        # ── NEW: Two-Stage Vision AI Pipeline ──
        # Stage 1: Use the TonguePredictor with LLaVA for advanced feature extraction
        predictor = TonguePredictor()
        predictor.predict(img=file_data.file, record_id=record.id, fun=write_result)

        # Wait for DB state update (tongue detection + segmentation)
        while True:
            result1 = get_result(img_db_path, db=db)
            if result1.state != 0:
                break
            await asyncio.sleep(1)

        result = get_result(img_db_path, db=db)
        if result.state != 1:
            return schemas.BaseModel(
                code=result.state,
                message="Image could not be processed",
                data=None
            )

        # Stage 1 Result: Get rich features from LLaVA Vision AI
        # The predictor stores the last result with detailed features
        last_result = getattr(predictor, '_last_result', None)
        if last_result and last_result.get("features_text"):
            feature = last_result["features_text"]
        else:
            # Fallback to legacy format if Vision AI failed
            feature = format_tongue_features(
                result.tongue_color, result.coating_color,
                result.tongue_thickness, result.rot_greasy
            )

        # Stage 2: Send rich features to DeepSeek LLM for diagnosis
        bot = UnifiedChatter(
            system_prompt=settings.SYSTEM_PROMPT
        )
        new_message = create_new_session(ID=user.id, db=db, tittle=name)
        session_new_id = new_message.id
        create_new_chat_records(db=db, content=user_input, session_id=session_new_id, role=1)
        return bot.report_stream_first(feature, user.id, db, session_new_id)
    else:
        return schemas.UploadResponse(
            code=201,
            message="operation failed",
            data=None
        )

@router_tongue_analysis.get("/record/{sessionid}", response_model=schemas.ChatSessionRecordsResponse)
async def get_chat_records_by_session(sessionid: int,
                                      db: Session = Depends(get_db),
                                      user: schemas.UserBase = Depends(get_current_user)
                                      ):
    if not user:
        return schemas.ChatSessionRecordsResponse(
            code=101,
            message="can not find user",
            data={"records": []}
        )
    else:
        chat_record = get_chat_record(ID=user.id, sessionid=sessionid, db=db)
        if chat_record == 102 or chat_record == 103:
            return schemas.ChatSessionRecordsResponse(
                code=chat_record,
                message="operation failed",
                data={"records": []}
            )
        else:
            records = []
            for record in chat_record:
                records.append(schemas.ChatRecordResponse(
                    content=record.content,
                    create_at=record.create_at,
                    role=record.role
                ))
            data_temp = {
                "records": records
            }
            return schemas.ChatSessionRecordsResponse(
                code=0,
                message="operation success",
                data=data_temp,
            )

@router_tongue_analysis.get("/session", response_model=schemas.SessionIdResponse)
async def get_chat_records_id(db: Session = Depends(get_db),
                              user: schemas.UserBase = Depends(get_current_user)):
    if not user:
        return schemas.SessionIdResponse(
            code=101,
            message="can not find user",
            data=[]
        )
    else:
        chat_id_records = get_all_chat_id(ID=user.id, db=db)
        data_temp = []
        for record in chat_id_records:
            data_temp.append(schemas.SessionId(
                session_id=record.id,
                name=record.tittle
            ))
        return schemas.SessionIdResponse(
            code=0,
            message="operation success",
            data=data_temp
        )

from ..orm.crud import feedback as crud_feedback

@router_tongue_analysis.post("/feedback")
async def submit_feedback(fb: schemas.FeedbackCreate,
                          db: Session = Depends(get_db),
                          user: schemas.UserBase = Depends(get_current_user)):
    if not user:
        return schemas.BaseResponse(
            code=101,
            message="can not find user",
            data=None
        )
    
    try:
        new_fb = crud_feedback.create_feedback(db=db, feedback=fb)
        return schemas.BaseResponse(
            code=0,
            message="Feedback saved successfully",
            data={"id": new_fb.id}
        )
    except Exception as e:
        return schemas.BaseResponse(
            code=500,
            message=f"Failed to save feedback: str{e}",
            data=None
        )
