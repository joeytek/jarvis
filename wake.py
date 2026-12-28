import subprocess, time
import numpy as np
from openwakeword.model import Model

model = Model(wakeword_models=["hey_jarvis"], inference_framework="onnx")
mic = subprocess.Popen(["arecord", "-q", "-t", "raw", "-f", "S16_LE", "-r", "16000", "-c", "1"],
                       stdout=subprocess.PIPE)
last = 0
while True:
    data = mic.stdout.read(2560)
    if len(data) < 2560:
        break
    score = max(model.predict(np.frombuffer(data, dtype=np.int16)).values())
    if score > 0.5 and time.time() - last > 3:
        last = time.time()
        print("WAKE", flush=True)
