import re
import time
import cv2


class VideoSource:
    """
    USB kamera / video dosyası için ortak VideoSource.

    Desteklenen parametre isimleri:
      - cam_w, cam_h, cam_fps
      - width, height, fps
      - backend ("v4l2" önerilir)
      - fourcc ("MJPG" önerilir, sorun olursa "YUYV")
      - buffersize (1 önerilir)
      - warmup (kaç frame okuyup ısındırsın)
      - verbose (log bas)
    """

    def __init__(
        self,
        source=0,
        cam_w=None,
        cam_h=None,
        cam_fps=None,
        width=None,
        height=None,
        fps=None,
        backend="v4l2",
        fourcc="MJPG",
        buffersize=1,
        warmup=5,
        verbose=False,
    ):
        self.verbose = bool(verbose)

        # --- source normalize ---
        # "/dev/video0" gelirse index'e çevir (OpenCV bazen daha stabil açar)
        if isinstance(source, str) and source.startswith("/dev/video"):
            m = re.search(r"(\d+)$", source)
            if m:
                source = int(m.group(1))

        # --- param normalize (cam_* > width/height/fps > defaults) ---
        w = cam_w if cam_w is not None else (width if width is not None else 640)
        h = cam_h if cam_h is not None else (height if height is not None else 480)
        f = cam_fps if cam_fps is not None else (fps if fps is not None else 30)

        self.source = source
        self.width = int(w)
        self.height = int(h)
        self.fps = int(f)
        self.backend = backend
        self.fourcc = fourcc
        self.buffersize = int(buffersize)
        self.warmup = int(warmup)

        # --- backend select ---
        api = 0
        if isinstance(source, int):
            if str(backend).lower() in ("v4l2", "cap_v4l2"):
                api = cv2.CAP_V4L2

        self.cap = cv2.VideoCapture(source, api) if api != 0 else cv2.VideoCapture(source)

        if not self.cap.isOpened():
            raise RuntimeError(f"❌ Kamera/Video açılamadı. source={source}, backend={backend}")

        # --- apply properties (USB kamerada MJPG genelde daha hızlı) ---
        try:
            if isinstance(source, int):
                if fourcc:
                    self.cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*str(fourcc)))
                if self.buffersize > 0:
                    # bazı sistemlerde desteklenir, bazılarında görmezden gelir
                    self.cap.set(cv2.CAP_PROP_BUFFERSIZE, self.buffersize)

                self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.width)
                self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.height)
                self.cap.set(cv2.CAP_PROP_FPS, self.fps)
        except Exception:
            pass

        # --- warmup ---
        for _ in range(max(0, self.warmup)):
            _ = self.cap.read()

        if self.verbose:
            aw = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH) or 0)
            ah = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT) or 0)
            afps = float(self.cap.get(cv2.CAP_PROP_FPS) or 0.0)
            print(
                f"[VideoSource] Active: {aw}x{ah} @ {afps:.2f} FPS, FOURCC={fourcc}, backend={backend}, source={source}"
            )

    def read(self):
        if not self.cap or not self.cap.isOpened():
            return None

        ret, frame = self.cap.read()
        if not ret or frame is None:
            return None

        return frame

    def release(self):
        try:
            if self.cap:
                self.cap.release()
        except Exception:
            pass
