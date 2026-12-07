import platform

print("=== Kaggle GPU Test ===")
print(f"Python: {platform.python_version()}")

try:
    import torch

    print(f"PyTorch: {torch.__version__}")
    print(f"CUDA available: {torch.cuda.is_available()}")

    if torch.cuda.is_available():
        gpu_count = torch.cuda.device_count()
        print(f"GPU count: {gpu_count}")

        for i in range(gpu_count):
            props = torch.cuda.get_device_properties(i)
            total_gib = props.total_memory / (1024 ** 3)

            print(f"GPU {i}: {props.name}")
            print(f"GPU {i} VRAM: {total_gib:.2f} GiB")

        print(f"CUDA version: {torch.version.cuda}")

        x = torch.rand(1000, 1000, device="cuda:0")
        y = x @ x

        print(f"Tensor device: {y.device}")
        print("GPU computation: SUCCESS")
    else:
        print("GPU computation: FAILED - CUDA unavailable")

except Exception as exc:
    print(f"ERROR: {exc}")
