from fastapi import FastAPI, Request, Depends, HTTPException
from fastapi.responses import StreamingResponse
import cv2, time

app = FastAPI()

# Cámara
camera = cv2.VideoCapture(0)

# Token secreto para acceso al streaming
SECRET_TOKEN = "mipassword123"

# Registro de accesos
access_log = []

def gen_frames():
    while True:
        success, frame = camera.read()
        if not success:
            break
        else:
            _, buffer = cv2.imencode('.jpg', frame)
            frame_bytes = buffer.tobytes()
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')

@app.get("/")
def root():
    return {"message": "Servidor de streaming activo"}

@app.get("/video_feed")
def video_feed(request: Request, token: str):
    # Validar token
    if token != SECRET_TOKEN:
        raise HTTPException(status_code=403, detail="Acceso no autorizado")

    # Registrar acceso con IP y hora
    access_log.append({
        "ip": request.client.host,
        "time": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())
    })
    print("Accesos registrados:", access_log)

    return StreamingResponse(gen_frames(), media_type="multipart/x-mixed-replace; boundary=frame")

@app.get("/logs")
def get_logs():
    """Ruta para ver quién accedió al streaming"""
    return {"access_log": access_log}
