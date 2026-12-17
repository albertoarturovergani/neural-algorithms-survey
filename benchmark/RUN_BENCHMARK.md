# Rerunning the benchmark

From this directory, activate a fresh Python 3.12 environment and run the following commands.

```sh
python -m pip install -r requirements-lock.txt
python run_all.py
```

The driver regenerates the data before fitting and scoring. It overwrites local outputs. To check a completed run without refitting, run `python verify.py` and `python verify_graph.py` in this directory. Keep generated files local. See the [project instructions](../README.md) for individual stages and plotting commands.
