import json
import platform

import torch

result = {
    "status": "success",
    "python": platform.python_version(),
    "pytorch": torch.__version__,
    "cuda_available": torch.cuda.is_available(),
    "gpu_count": torch.cuda.device_count(),
    "gpus": [
        {
            "index": i,
            "name": torch.cuda.get_device_name(i),
            "memory_gib": round(
                torch.cuda.get_device_properties(i).total_memory / 1024**3,
                2,
            ),
        }
        for i in range(torch.cuda.device_count())
    ],
}

with open("/kaggle/working/result.json", "w") as f:
    json.dump(result, f, indent=2)

print(json.dumps(result, indent=2))
