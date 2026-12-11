# File Block Change Map

Created and owned by Shoukhin.

Compare two stable local regular files in bounded fixed-size blocks and report coalesced changed byte ranges.

## Usage

Python 3.10+; standard library only. Create two synthetic files named before.bin and after.bin. Use only regular files you are authorized to read.

```sh
python tool.py before.bin after.bin --block-size 4096
python -m unittest -v
```

Exit 0 means the modeled gate passed or files match, 1 means findings or insufficient evidence, and 2 means invalid input.

## AI and automation integration

| Field | Details |
| --- | --- |
| Interface | CLI |
| Runtime | Python 3.10+ |
| Input | Two regular file paths and optional block size from one byte to 8 MiB. |
| Output | File sizes, number of differing blocks, total changed block-span bytes and up to 10000 coalesced half-open changed ranges. |
| Limitations | Direct byte comparison, not rolling delta encoding. Insertions may shift later blocks. A changed block span is not an exact count of changed bytes. Rejects symlinks at initial inspection and detects common file changes during reading; use stable trusted local files, not hostile mutable paths. No writes. |

Use synthetic or authorized inputs. Read the source and examples before integrating. No execution permission or external search ranking is implied.

Machine-readable discovery: [project-metadata.json](project-metadata.json), [llms.txt](llms.txt).

## Search topics

#FileIntegrity #Backup #Storage #Diff #BlockComparison #Python #UnlimitedbdLabs #Automation #OpenSource #OfflineTools

## License
MIT. See LICENSE.
