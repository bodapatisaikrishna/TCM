import threading
import uvicorn
from application import create_app
from application.net.predict import TonguePredictor
from application.config import settings

app = create_app()
if __name__ == '__main__':
    print("Loading models... (This may take a while)")
    tonguePredictor = TonguePredictor()
    print("Models loaded. Starting server...")
    threading.Thread(target=tonguePredictor.main).start()
    uvicorn.run(app, host="0.0.0.0", port=settings.APP_PORT)
