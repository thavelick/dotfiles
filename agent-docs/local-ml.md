# Local machine-learning jobs

The user's machine is an M4 Mac Studio with 16 cores and 128 GB of memory. A
PyTorch job on its GPU (the MPS backend) once hung the GPU driver and forced a
reboot, which also wiped `/private/tmp`. Run local ML, audio and video jobs so
a runaway job cannot take the machine down:

- Look for an MLX port of the model first, or run on the CPU. On the CPU path,
  hide MPS from torch so a library cannot pick it up.
- Use the GPU in short chunks with a sleep between them. Cap memory with
  `mx.set_memory_limit`, which is only a soft cap, so also abort in-process
  when usage climbs and run an external watchdog.
- Leave two CPU cores free: at most 12 threads, under `nice`.
- Log a slow job to a file, so it can run in the background and be tailed.
- Keep resumable work next to the output, outside `/tmp`.
- In a `pgrep -f` watchdog, bracket the first letter (`[p]ython`) so the
  watchdog does not match itself.
