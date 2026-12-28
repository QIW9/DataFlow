# 各分支 CPU/API 回归 / Per-branch CPU and API results

[返回索引 / Index](README.md) · [环境和命令 / Environment and commands](VERIFICATION.md) · [下载数据 / CSV](branches.csv)

每个分支从独立工作目录运行下方命令。修复前基线也使用同一选择。表内均为实际 pytest 摘要，每行返回码为 0，无跳过和失败。各行大量重叠。B54 使 43 个已有测试被选中。未选中项包括 GPU 和未标记的测试，B55 另行执行。

The command below ran separately in each branch checkout and on the base. Each row gives the actual pytest summary for an exit code of zero, with no failures or skips. Rows overlap heavily. B54 selects 43 more existing tests. Deselections include GPU and unmarked cases. B55 was also run separately.

```bash
python -B -m pytest -m 'cpu or api' -q -ra --tb=short -p no:cacheprovider
```

| 版本 / Revision | 提交 / Commit | pytest |
|---|---|---|
| 基线 / Base | [3de5207](https://github.com/QIW9/DataFlow/commit/3de520793fcf650d92444a3ab61b080a47891042) | 808 passed, 48 deselected, 23 warnings in 106.89s (0:01:46) |
| [B01](B01/PR.md) | [5f70342](https://github.com/QIW9/DataFlow/commit/5f703425a194e0690c0212f41ced280f8ec13746) | 810 passed, 48 deselected, 23 warnings in 111.48s (0:01:51) |
| [B02](B02/PR.md) | [449b476](https://github.com/QIW9/DataFlow/commit/449b476b8804f86771d3745d7207dfc99efa3762) | 828 passed, 48 deselected, 25 warnings in 108.36s (0:01:48) |
| [B03](B03/PR.md) | [54bb4ec](https://github.com/QIW9/DataFlow/commit/54bb4ecc6e1d495976fe0d7b10f01ea1ac7571bd) | 812 passed, 48 deselected, 23 warnings in 112.38s (0:01:52) |
| [B04](B04/PR.md) | [6ef73fe](https://github.com/QIW9/DataFlow/commit/6ef73fe0546c62af14cc034a24bb418addf5d369) | 814 passed, 48 deselected, 23 warnings in 111.69s (0:01:51) |
| [B05](B05/PR.md) | [446f58f](https://github.com/QIW9/DataFlow/commit/446f58fc6578d9ba81b05407774d1342fc4e3965) | 810 passed, 48 deselected, 23 warnings in 116.41s (0:01:56) |
| [B06](B06/PR.md) | [a0512ae](https://github.com/QIW9/DataFlow/commit/a0512ae7471e9e511363d34f9010650b845af553) | 814 passed, 48 deselected, 23 warnings in 99.61s (0:01:39) |
| [B07](B07/PR.md) | [dd305f6](https://github.com/QIW9/DataFlow/commit/dd305f6a25d40e10652664555e9b26da975d49b5) | 815 passed, 48 deselected, 23 warnings in 106.84s (0:01:46) |
| [B08](B08/PR.md) | [5531df6](https://github.com/QIW9/DataFlow/commit/5531df68d0b3fbceb79791bb4e154bab652691b9) | 815 passed, 48 deselected, 23 warnings in 101.55s (0:01:41) |
| [B09](B09/PR.md) | [ec2be59](https://github.com/QIW9/DataFlow/commit/ec2be5971f180321a948b609e29af28c527f5e78) | 818 passed, 48 deselected, 23 warnings in 104.79s (0:01:44) |
| [B10](B10/PR.md) | [ef3f0f3](https://github.com/QIW9/DataFlow/commit/ef3f0f30ff96bf97d636fd82eab2e0c23bbc6c8b) | 825 passed, 48 deselected, 23 warnings in 99.31s (0:01:39) |
| [B11](B11/PR.md) | [4fefb73](https://github.com/QIW9/DataFlow/commit/4fefb73ce6ffdd6f2a4d494df46cc4402d7e01aa) | 810 passed, 48 deselected, 23 warnings in 112.42s (0:01:52) |
| [B12](B12/PR.md) | [f3d452d](https://github.com/QIW9/DataFlow/commit/f3d452df4208cba17423798aeb3ce165c2fa5f02) | 812 passed, 48 deselected, 23 warnings in 109.47s (0:01:49) |
| [B13](B13/PR.md) | [a74cbbc](https://github.com/QIW9/DataFlow/commit/a74cbbca4b9bafe99e149b072ddaadc0b3029a52) | 814 passed, 48 deselected, 23 warnings in 108.44s (0:01:48) |
| [B14](B14/PR.md) | [a378e07](https://github.com/QIW9/DataFlow/commit/a378e073a1a494802db1c5c28b15c5d877336ec4) | 809 passed, 48 deselected, 23 warnings in 107.91s (0:01:47) |
| [B15](B15/PR.md) | [9168c15](https://github.com/QIW9/DataFlow/commit/9168c15eff29a0931f0f69b049c09c8d839dc708) | 811 passed, 48 deselected, 23 warnings in 105.91s (0:01:45) |
| [B16](B16/PR.md) | [d6707c7](https://github.com/QIW9/DataFlow/commit/d6707c7dd22e4813aff87c0dcd15cb221cb30295) | 809 passed, 48 deselected, 23 warnings in 111.70s (0:01:51) |
| [B17](B17/PR.md) | [66853da](https://github.com/QIW9/DataFlow/commit/66853dab4a0994d4bfdcf8f6afc458e9259190f9) | 816 passed, 48 deselected, 23 warnings in 109.43s (0:01:49) |
| [B18](B18/PR.md) | [229df9b](https://github.com/QIW9/DataFlow/commit/229df9ba3ad259e3ae8f318bf4d3301654396f97) | 838 passed, 48 deselected, 23 warnings in 110.77s (0:01:50) |
| [B19](B19/PR.md) | [11f96ac](https://github.com/QIW9/DataFlow/commit/11f96ac28336a096b32cf80802c24b5c31096d81) | 811 passed, 48 deselected, 23 warnings in 110.81s (0:01:50) |
| [B20](B20/PR.md) | [19a71b7](https://github.com/QIW9/DataFlow/commit/19a71b7ee9774e84e495211d7f45c0f520c1da1f) | 810 passed, 48 deselected, 23 warnings in 116.61s (0:01:56) |
| [B21](B21/PR.md) | [2c1de9f](https://github.com/QIW9/DataFlow/commit/2c1de9fef06c42283cd3044bebf9ad547b585732) | 810 passed, 48 deselected, 23 warnings in 111.43s (0:01:51) |
| [B22](B22/PR.md) | [d2525cf](https://github.com/QIW9/DataFlow/commit/d2525cf454301a1f6fe6b6b866d062a7f97b5882) | 812 passed, 48 deselected, 23 warnings in 107.66s (0:01:47) |
| [B23](B23/PR.md) | [cc5df2d](https://github.com/QIW9/DataFlow/commit/cc5df2d91241c31cd707d7023a8d038b78805b77) | 810 passed, 48 deselected, 23 warnings in 106.05s (0:01:46) |
| [B24](B24/PR.md) | [c295b89](https://github.com/QIW9/DataFlow/commit/c295b89311285cd71b3c01de82b1ff8f8dc3d2e8) | 809 passed, 48 deselected, 23 warnings in 107.37s (0:01:47) |
| [B25](B25/PR.md) | [47729db](https://github.com/QIW9/DataFlow/commit/47729dbf54ab3d10b7f7532181a9e35df98d5721) | 809 passed, 48 deselected, 23 warnings in 102.68s (0:01:42) |
| [B26](B26/PR.md) | [965db80](https://github.com/QIW9/DataFlow/commit/965db80d9cc9e7063064ac30f33c493f878ea632) | 814 passed, 48 deselected, 23 warnings in 104.25s (0:01:44) |
| [B27](B27/PR.md) | [8270d95](https://github.com/QIW9/DataFlow/commit/8270d95ce7c6ecbe113119dbc1a6da4982719b3f) | 811 passed, 48 deselected, 23 warnings in 114.49s (0:01:54) |
| [B28](B28/PR.md) | [02d8143](https://github.com/QIW9/DataFlow/commit/02d814387205e3425143c1987059e94ee3ace796) | 812 passed, 48 deselected, 23 warnings in 114.39s (0:01:54) |
| [B29](B29/PR.md) | [1d359d5](https://github.com/QIW9/DataFlow/commit/1d359d5f5b439eed033c3c29234ea63066459f65) | 810 passed, 48 deselected, 23 warnings in 103.98s (0:01:43) |
| [B30](B30/PR.md) | [654b04f](https://github.com/QIW9/DataFlow/commit/654b04f54bad69e98e6c30f003f261265d57a542) | 813 passed, 48 deselected, 23 warnings in 108.54s (0:01:48) |
| [B31](B31/PR.md) | [96ce7db](https://github.com/QIW9/DataFlow/commit/96ce7db626205a188ef9d7be7b4e39bd7a01fad7) | 813 passed, 48 deselected, 23 warnings in 112.34s (0:01:52) |
| [B32](B32/PR.md) | [a2e64cb](https://github.com/QIW9/DataFlow/commit/a2e64cbeafd3daccdc74fb82d5c0c1e7b73ccde3) | 814 passed, 48 deselected, 23 warnings in 104.88s (0:01:44) |
| [B33](B33/PR.md) | [b1cdae0](https://github.com/QIW9/DataFlow/commit/b1cdae081326b942747ebac691d126d63fdfd037) | 811 passed, 48 deselected, 23 warnings in 101.79s (0:01:41) |
| [B34](B34/PR.md) | [6a4f3c6](https://github.com/QIW9/DataFlow/commit/6a4f3c6186db10952ada2b3e6001833be41d6a2f) | 814 passed, 48 deselected, 23 warnings in 102.56s (0:01:42) |
| [B35](B35/PR.md) | [dc1a504](https://github.com/QIW9/DataFlow/commit/dc1a504fb01863c88eb49967028b2e8c949114aa) | 810 passed, 48 deselected, 23 warnings in 103.37s (0:01:43) |
| [B36](B36/PR.md) | [dc0c782](https://github.com/QIW9/DataFlow/commit/dc0c7824bc265a6ac22a7f4a7e3103916c5082ab) | 811 passed, 48 deselected, 23 warnings in 103.45s (0:01:43) |
| [B37](B37/PR.md) | [a7e0eba](https://github.com/QIW9/DataFlow/commit/a7e0eba1cb49c67b3d77058f55d9b603fac0c159) | 810 passed, 48 deselected, 23 warnings in 108.42s (0:01:48) |
| [B38](B38/PR.md) | [59f4864](https://github.com/QIW9/DataFlow/commit/59f4864e561f9c1a7723a147af9b0ced1c039d16) | 817 passed, 48 deselected, 23 warnings in 111.74s (0:01:51) |
| [B39](B39/PR.md) | [a86c263](https://github.com/QIW9/DataFlow/commit/a86c26383e38248892dd46f3c37b741cf62f82c0) | 811 passed, 48 deselected, 23 warnings in 112.75s (0:01:52) |
| [B40](B40/PR.md) | [82165ec](https://github.com/QIW9/DataFlow/commit/82165ecfd05399a6de04063be8d374ef867764bb) | 809 passed, 48 deselected, 23 warnings in 109.03s (0:01:49) |
| [B41](B41/PR.md) | [44880bc](https://github.com/QIW9/DataFlow/commit/44880bc0ada3020fe5c8c2caed1e0dba2c496a4e) | 810 passed, 48 deselected, 23 warnings in 104.83s (0:01:44) |
| [B42](B42/PR.md) | [111349e](https://github.com/QIW9/DataFlow/commit/111349e4593d610037f2fef6e9ebab948f74c426) | 809 passed, 48 deselected, 23 warnings in 108.59s (0:01:48) |
| [B43](B43/PR.md) | [76002e3](https://github.com/QIW9/DataFlow/commit/76002e3de3866796e44c62e040a6c183ae4592ad) | 809 passed, 48 deselected, 23 warnings in 109.16s (0:01:49) |
| [B44](B44/PR.md) | [60a7097](https://github.com/QIW9/DataFlow/commit/60a7097f11db78c0f2d543be317d7456fff333dd) | 812 passed, 48 deselected, 23 warnings in 111.32s (0:01:51) |
| [B45](B45/PR.md) | [621e8ce](https://github.com/QIW9/DataFlow/commit/621e8cee7087bc3e5872c65060167088a59e7532) | 816 passed, 48 deselected, 23 warnings in 109.65s (0:01:49) |
| [B46](B46/PR.md) | [4536417](https://github.com/QIW9/DataFlow/commit/4536417ba976e4f166ad637da32bc42e3ac0ebb6) | 810 passed, 48 deselected, 23 warnings in 111.82s (0:01:51) |
| [B47](B47/PR.md) | [82a31e6](https://github.com/QIW9/DataFlow/commit/82a31e6f4fcaa9e5695cceaa01e9f681a06eb5fd) | 809 passed, 48 deselected, 23 warnings in 113.41s (0:01:53) |
| [B48](B48/PR.md) | [d46ac67](https://github.com/QIW9/DataFlow/commit/d46ac67c55a96bf0d0e7e48dd94c5cd03817a1d9) | 809 passed, 48 deselected, 23 warnings in 116.63s (0:01:56) |
| [B49](B49/PR.md) | [f2f937b](https://github.com/QIW9/DataFlow/commit/f2f937bd0bc647296925199261dac042463ef765) | 809 passed, 48 deselected, 23 warnings in 115.13s (0:01:55) |
| [B50](B50/PR.md) | [81425c5](https://github.com/QIW9/DataFlow/commit/81425c5be2b940aeb6567943664dd95169c8e5df) | 810 passed, 48 deselected, 23 warnings in 158.28s (0:02:38) |
| [B51](B51/PR.md) | [86f9ce2](https://github.com/QIW9/DataFlow/commit/86f9ce2f2270b670c54413a2b46e58866123fab1) | 812 passed, 48 deselected, 23 warnings in 112.97s (0:01:52) |
| [B52](B52/PR.md) | [7cf0852](https://github.com/QIW9/DataFlow/commit/7cf085217a78c03bfd286d74bc3554bcf22a8922) | 810 passed, 48 deselected, 23 warnings in 111.26s (0:01:51) |
| [B53](B53/PR.md) | [5a84459](https://github.com/QIW9/DataFlow/commit/5a84459277ade7706e6d9c5cd85cac790115d9a3) | 814 passed, 48 deselected, 23 warnings in 118.98s (0:01:58) |
| [B54](B54/PR.md) | [236bd5a](https://github.com/QIW9/DataFlow/commit/236bd5a97dc36797ce9fb34c6336cebb697602bf) | 851 passed, 5 deselected, 23 warnings in 106.25s (0:01:46) |
| [B55](B55/PR.md) | [aba1c53](https://github.com/QIW9/DataFlow/commit/aba1c538079d60c02baecdf1946bcff2aa16172e) | 808 passed, 48 deselected, 23 warnings in 102.91s (0:01:42) |
| 临时合并 / Combined | [本地文件树 / Local tree](INTEGRATION.md) | 1097 passed, 5 deselected, 23 warnings in 216.66s (0:03:36) |

## 日志解读 / Reading the logs

基线和 54 个独立分支在 pytest 打印摘要后还有一段 `Logging error`。`LazyFileStorage` 的 `atexit` 回调试图向已关闭的输出流记录 `no dirty buffers`，触发 `ValueError: I/O operation on closed file.`。这段日志出现在进程退出期间，pytest 返回码仍为 0，表中保留原始警告计数。[B12](B12/PR.md) 和合并版没有该退出日志。

The base and 54 independent branches also printed `Logging error` after the pytest summary. The `atexit` hook in `LazyFileStorage` tried to log `no dirty buffers` to a closed stream, raising `ValueError: I/O operation on closed file.` during shutdown. Pytest still exited with status zero. The table preserves pytest's warning counts. This diagnostic was absent on [B12](B12/PR.md) and on the combined tree.

[B02](B02/PR.md) 的两项批次缓存测试还会触发 pandas 的 `SettingWithCopyWarning`。这些用例在合并 [B06](B06/PR.md) 后没有再触发该警告。

Two batch-cache tests on [B02](B02/PR.md) also triggered pandas `SettingWithCopyWarning`. The same tests ran without this warning on the combined tree containing [B06](B06/PR.md).
