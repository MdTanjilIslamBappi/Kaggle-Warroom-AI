packages = ["transformers", "accelerate", "bitsandbytes"]

for package in packages:
    try:
        module = __import__(package)
        print(f"{package}: {getattr(module, '__version__', 'installed')}")
    except Exception as exc:
        print(f"{package}: NOT AVAILABLE ({exc})")
