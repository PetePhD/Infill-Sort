# An introduction to Infill Sort

*By Peter Nooteboom, PhD*

A lab result can show up on a patient's timeline hours after the specimen was drawn. Now imagine four late results all belong between the same two entries. Why should the computer move the same records aside four times?

That question led me to **Infill Sort**. The first late result identifies a gap in the timeline. Each result that follows can join the group if it fits between those same two neighbors, even when the results arrive out of order. Infill Sort puts the group in order and makes room for it once.

In a benchmark of 359 out-of-order lab timelines from the public eICU demo, at least two consecutive arrivals fit the same gap in 323 timelines. Grouping reduced relocations of previously filed records from 119,479 to 22,757. On the test machine, Infill Sort took about a third as long as the TimSort implementation in that comparison.

Only 51 timelines contained a group that needed sorting inside the gap. That detail helps explain another result. A simpler rule that grouped just the ascending arrivals was essentially tied with Infill. On mobile uploads, supplying the start of the new batch made a direct merge faster still.

The question I'd ask of any timeline system is whether it keeps the boundary of each incoming batch. If that information has been lost, the records themselves may still tell us which ones belong together.

Infill Sort applies a grouping idea Riku Saikkonen described for search trees in 2009 to a stable sort on arrays. [Animation and code](../README.md) · [Experiment and comparisons](benchmarks.md) · [Saikkonen, §7.3](https://aaltodoc.aalto.fi/bitstreams/9a781757-4b1e-44e4-b8ef-460e11f2fc72/download#page=134)
