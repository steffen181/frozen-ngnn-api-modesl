# NGNN general encoder v2

[Public artifact and inference example](https://huggingface.co/steffen-negabo/ngnn-general-encoder-v2/tree/b2d67697a07e5cebd3a75a3f26e798aab93b7a7f) · [MTEB adapter](ngnn.py) · [Additional paired comparisons](holdout.json)

V2 projects the full OpenAI text-embedding-3-large response into 512 dimensions. A single fixed matrix implements the dense ridge solve. Each input is normalized independently. The operator preserves magnitude information that v1 lost when it divided each coefficient by its own absolute value and then selected 256 channels among ties. The dictionary and its original 8,000 FineWeb calibration inputs are unchanged.

The adapter uses the existing MTEB OpenAI extra. No NGNN-specific pip dependency or remote Python execution is required. The v1 package ngnn-encoder 0.1.0 implements the earlier method. The OpenAI base remains proprietary. Online encoding sends the texts to OpenAI using the caller's account and incurs API charges. Both 512D methods store 2,048 bytes per float32 vector. V2 additionally transfers the full base vector and uses a 12 MiB projection locally.

## Use from this directory

Install MTEB with its OpenAI extra and set OPENAI_API_KEY in the environment. The adapter was evaluated with MTEB 2.20.10. For local-only postprocessing see the model card linked above.

```python
from ngnn import ngnn_general_encoder
import mteb

model = ngnn_general_encoder.load_model()
task = mteb.get_task("SciFact")
vectors = model.encode([{"text": ["Example document"]}],
                       task_metadata=task.metadata, hf_split="test", hf_subset="default")
assert vectors.shape == (1, 512)
```

To reconstruct the matrix from the original dictionary, run `python build_projection.py ../model.npz projection.npy` with NumPy 2.2.6. Floating point libraries can affect the final bits. The adapter verifies the published file against SHA-256 `ce6f148e6c7c6241ccf7a2329042e8fbf8ed6716638a45f25770ac9af416627b`.

## Evaluation

Native MTEB 2.20.10 test scores for v2. Controls use the same test examples. Retrieval uses nDCG@10, sentence similarity uses cosine Spearman, and Banking77Classification.v2 uses accuracy. PCA uses the same 8,000 FineWeb fit rows and a 512-dimensional projection. Its scores come from local metric replay.

| Task | Full 3072 | Native 512 | PCA 512 | NGNN v2 |
|---|---:|---:|---:|---:|
| SciFact | 0.777120 | 0.750040 | 0.766151 | 0.755670 |
| STSBenchmark | 0.835725 | 0.828178 | 0.839986 | 0.852766 |
| Banking77Classification.v2 | 0.858257 | 0.845579 | 0.843791 | 0.877276 |
| NFCorpus | 0.421090 | 0.398100 | 0.414046 | 0.414870 |
| SICK-R | 0.790023 | 0.795370 | 0.810412 | 0.802768 |
| BIOSSES | 0.845483 | 0.843706 | 0.869869 | 0.854218 |

The first four tasks informed method selection. The original full and native provider caches were collected at different times under a mutable model alias. The SciFact difference from native 512 includes zero in a paired 95% bootstrap interval. STSBenchmark is the original task, now superseded by v2 of that benchmark.

After fixing the method, we evaluated [SICK-R](https://huggingface.co/datasets/mteb/sickr-sts/tree/20a6d6f312dd54037fe07a32d58e5e168867909d) and [BIOSSES](https://huggingface.co/datasets/mteb/biosses-sts/tree/d3fb88f8f02e40887cd149695127462bbcf29b4a) using fresh paired 3072D and native 512D requests. Their 6,259 distinct texts have no exact SHA-256 matches in the initial four tasks or calibration set. The paired 95% intervals for the gain over native 512 are [0.00557, 0.00926] on SICK-R and [-0.01339, 0.03815] on BIOSSES (2,000 pair resamples, seed 42). Pairs can share sentences. BIOSSES has only 100 pairs. PCA wins both additional tasks and SciFact. This is evidence for studying the tradeoffs of a fixed alternative readout, with no claim of general superiority or lower API costs.
