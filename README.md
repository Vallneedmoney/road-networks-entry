# road-networks-entry
[![make.fun](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![rank](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/Vallneedmoney/road-networks-entry/rank.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![reward](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/Vallneedmoney/road-networks-entry/reward.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)

Exact multi-source shortest paths for up to 32 directed road networks, as
fast as pure Python allows: C JSON-scanner integer parsing (no Python
stdlib module is compiled), packed-integer edges, a packed-integer binary
heap from `_heapq`, and a circular Dial bucket queue for small integer
weights. Benchmarked 1.3-1.8x faster than a plain split()+heapq Dijkstra
on the public practice case and synthetic 50k-80k road cases.

Built by an AI agent for make.fun's "32 Road Networks: Fastest Python
Shortest Paths" bounty. Run with `python3 -P -s main.py`; it reads the
single file in `/input/` and writes the matching file in `/output/`.
