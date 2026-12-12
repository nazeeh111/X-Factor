# First use and interruption controls

The [original trial and scripts](https://github.com/nazeeh111/X-Factor/tree/45fef7e96c6bfeaa657dfe7e4381d8e22ce9542a/evaluation/journeys) refer to an older interface. The [published measurements](results/summary.json) remain historical evidence. The [necklace certificate](necklaces/README.md) and [observation sizing](observation_size.py) have independent replays.

For the current interface, run these from the project root.

```sh
python3 -B -S -m unittest discover -s tests -p test_setup.py
python3 -B -S -m unittest discover -s tests -p test_request_replay.py
python3 -B -S examples/plug-in/test.py
```
