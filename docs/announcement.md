# Inventing Infill Sort

*By Peter Nooteboom, PhD*

I created **Infill Sort**, a new stable array sorting algorithm for records that arrive late. A lab result can show up on a patient’s timeline hours after the specimen was drawn. If four late results belong between the same two entries, why move the same records aside four times?

Suppose two neighboring entries are at 9 and 10 a.m. A result with a draw time of 9:40 arrives, followed by results from 9:10, 9:50 and 9:20. The first result identifies the gap. Each arrival can join the group until one falls outside those same two neighbors. Here, all four fit even though their times jump back and forth. Infill Sort orders them by draw time and inserts them together. The later entries move aside once.

In a benchmark of 359 out-of-order lab timelines from the public eICU demo, at least two consecutive arrivals fit the same gap in 323 timelines. Grouping reduced relocations of previously filed records from 119,479 to 22,757. On the test machine, Infill Sort took about a third as long as the TimSort implementation in that comparison.

Only 51 timelines contained a group that needed sorting inside the gap. That detail helps explain another result. A simpler rule that grouped just the ascending arrivals was essentially tied with Infill. On mobile uploads, supplying the start of the new batch made a direct merge faster still.

The question I'd ask of any timeline system is whether it keeps the boundary of each incoming batch. If that information has been lost, the records themselves may still tell us which ones belong together.

Infill Sort applies a grouping idea Riku Saikkonen described for search trees in 2009 to a stable sort on arrays. [Animation and code](../README.md) · [Experiment and comparisons](benchmarks.md) · [Saikkonen, §7.3](https://aaltodoc.aalto.fi/bitstreams/9a781757-4b1e-44e4-b8ef-460e11f2fc72/download#page=134)
