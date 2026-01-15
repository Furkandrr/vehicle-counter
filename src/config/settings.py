from dataclasses import dataclass


@dataclass
class AppConfig:
    # ----------------------------
    # Video / Camera
    # ----------------------------
    source: object = 0              # 0 veya "/dev/video0" veya "video.mp4"

    cam_backend: str = "v4l2"       # Linux/RPi için önerilir
    cam_fourcc: str = "MJPG"        # VMware bozulursa "YUYV" deneyin
    cam_width: int = 640
    cam_height: int = 480
    cam_fps: int = 30
    cam_buffersize: int = 1         # düşük latency için 1 iyi
    cam_warmup: int = 5             # ilk frame’ler için ısınma
    cam_verbose: bool = True

    # ----------------------------
    # Processing
    # ----------------------------
    width: int = 640
    height: int = 480

    use_blur: bool = False
    blur_kernel: int = 5

    # ROI
    roi_x: int = 0
    roi_y: int = 0
    roi_w: int = 640
    roi_h: int = 480
    use_roi_cropped: bool = True    # cropped genelde daha hızlı

    # ----------------------------
    # Background / Morphology (debug)
    # ----------------------------
    mog2_history: int = 200
    mog2_var_threshold: int = 25
    mog2_detect_shadows: bool = False

    morph_kernel_size: int = 3
    morph_iterations: int = 1

    # ----------------------------
    # YOLO
    # ----------------------------
    yolo_model: str = "yolov8n.pt"
    yolo_conf: float = 0.35
    yolo_device: object = None      # None/"cpu"/"cuda"
    yolo_classes: tuple = (2, 5, 7) # car, bus, truck

    # ----------------------------
    # Tracker
    # ----------------------------
    trk_max_disappeared: int = 20
    trk_max_distance: int = 60

    # ----------------------------
    # Counting
    # ----------------------------
    count_line_y: object = None     # None ise roi_h'nin ortası
    count_line_offset: int = 8
    count_direction: str = "both"
    count_cooldown_frames: int = 12

    # ----------------------------
    # Runtime / UI
    # ----------------------------
    frame_skip: int = 0             # Pi'de performans için 1-2 deneyin
    wait_ms: int = 1

    fullscreen: bool = False
    window_w: int = 1280
    window_h: int = 720

    show_boxes: bool = True
    show_line: bool = False
    show_count_on_screen: bool = True

    # ----------------------------
    # Metrics
    # ----------------------------
    metrics_path: str = "logs/metrics.jsonl"
    metrics_every_n_frames: int = 30
