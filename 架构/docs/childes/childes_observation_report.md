# CHILDES 中文普通话样例统计与观察报告

负责人：窦宇浩
数据位置：`D:/desk/SRTP/feishu/week1-2`

## 1. 数据处理范围

本次实际下载并解压了 3 个 CHILDES 中文普通话语料包：`LiReading`、`Tong`、`ZhouNarratives`。共解析出 472 个 `.cha` 文件，129433 个说话人话轮，其中目标儿童话轮约 42728 条。

| 语料库 | 文件数 | 总话轮 | 儿童话轮 | 儿童平均长度 | 儿童中位长度 | P90长度 | 年龄示例 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| LiReading | 214 | 76779 | 22609 | 5.17 | 4.0 | 11 | 3;02., 3;09., 3;10., 3;11., 4;00., 4;01. |
| Tong | 22 | 33007 | 10129 | 4.24 | 4 | 8 | 1;07.18, 1;08.22, 1;09.19, 1;10.17, 1;11.21, 2;00.19 |
| ZhouNarratives | 236 | 19647 | 9990 | 7.85 | 7 | 14 | 3;, 4;, 5;, 6; |

说明：这里的“长度”是清洗后的中文字符数近似值，不等同于严格 MLU。它能反映儿童话轮短长趋势，后续精确 MLU 需要结合分词和 CHAT 标注进一步处理。

## 2. 关键观察

### 2.1 低龄自然互动更适合短句和二选一

`Tong` 的目标儿童话轮中位长度约 4 个汉字，P90 也只有 8 个汉字。低龄儿童真实表达常常非常短，项目中 2-3 岁策略应优先使用短句、复述和二选一提示。

### 2.2 阅读场景中也存在大量短答

`LiReading` 覆盖 3-6 岁阅读相关互动，目标儿童话轮中位长度仍约 4 个汉字。说明即便在阅读/共读任务中，儿童也经常只给出短答、关键词或片段式描述。因此亲子共读场景的 AI 不应默认儿童能回答开放式长问题。

### 2.3 叙事任务明显更长，但仍需要支架

`ZhouNarratives` 的目标儿童话轮平均长度约 7.85，中位长度约 7，P90 约 14。它更接近项目中的“共同讲述”场景，说明 5-6 岁儿童可以说出连续事件，但系统仍应围绕人物、地点、时间顺序和因果关系做支架。

### 2.4 项目当前年龄分层基本合理

真实语料统计支持当前策略配置里的句长控制：低龄儿童适合 3-5 字/短句提示，4-5 岁适合 8 字左右的扩展复述，5-6 岁在共同讲述中可以进入 12 字左右的因果追问，但仍不宜一次问多个问题。

## 3. 样例观察

以下只保留少量短摘录用于内部观察，不作为项目公开语料直接复制。项目语料库应使用改写后的合成样例。

### Tong_low_age

| 语料库 | 文件 | 年龄 | 儿童话轮 | 长度 |
| --- | --- | --- | --- | ---: |
| Tong | `Tong\010718.cha` | 1;07.18 | 白色的 | 3 |
| Tong | `Tong\010718.cha` | 1;07.18 | 红色的 | 3 |
| Tong | `Tong\010718.cha` | 1;07.18 | 白色 的 | 3 |
| Tong | `Tong\010718.cha` | 1;07.18 | ong2色 | 1 |
| Tong | `Tong\010718.cha` | 1;07.18 | 蓝 | 1 |
| Tong | `Tong\010718.cha` | 1;07.18 | 汽车 | 2 |
| Tong | `Tong\010718.cha` | 1;07.18 | 还 有 汽车 | 4 |
| Tong | `Tong\010718.cha` | 1;07.18 | 笔 | 1 |

### LiReading_3_4

| 语料库 | 文件 | 年龄 | 儿童话轮 | 长度 |
| --- | --- | --- | --- | ---: |
| LiReading | `LiReading\4\r4yfi1.cha` | 3;10. | 对 | 1 |
| LiReading | `LiReading\4\r4yfi1.cha` | 3;10. | 然后 它 眼睛 里面 就是 这 个 人 | 12 |
| LiReading | `LiReading\4\r4yfi1.cha` | 3;10. | 然后 你 的 眼睛 里面 有 我 | 10 |
| LiReading | `LiReading\4\r4yfi1.cha` | 3;10. | 我 的 眼睛 里面 有 你 | 8 |
| LiReading | `LiReading\4\r4yfi1.cha` | 3;10. | 对 吗 | 2 |
| LiReading | `LiReading\4\r4yfi1.cha` | 3;10. | 然后 把 它 带 回家 了 | 8 |
| LiReading | `LiReading\4\r4yfi1.cha` | 3;10. | 然后 他 下班 了 | 6 |
| LiReading | `LiReading\4\r4yfi1.cha` | 3;10. | 洗澡 | 2 |

### LiReading_5_6

| 语料库 | 文件 | 年龄 | 儿童话轮 | 长度 |
| --- | --- | --- | --- | ---: |
| LiReading | `LiReading\4\r4yfl8.cha` | 5;11. | 他们 在 吃 饭 时候 有 一 个 小 狗 | 12 |
| LiReading | `LiReading\4\r4yfl8.cha` | 5;11. | 妈妈 做 一 张 桌子 | 7 |
| LiReading | `LiReading\4\r4yfl8.cha` | 5;11. | 然后 呢 小 狗 还有 小 狗 在 吃 饭 | 12 |
| LiReading | `LiReading\4\r4yfl8.cha` | 5;11. | 三 个 小 狗 在 吃 汤 | 7 |
| LiReading | `LiReading\4\r4yfl8.cha` | 5;11. | 还有 小 狗 咬 骨头 | 7 |
| LiReading | `LiReading\4\r4yfl8.cha` | 5;11. | 然后 我们 需要 一 个 木头 | 10 |
| LiReading | `LiReading\4\r4yfl8.cha` | 5;11. | 我们 需要 木头 | 6 |
| LiReading | `LiReading\4\r4yfl8.cha` | 5;11. | 再 再见 | 3 |

### ZhouNarratives_5_6

| 语料库 | 文件 | 年龄 | 儿童话轮 | 长度 |
| --- | --- | --- | --- | ---: |
| ZhouNarratives | `ZhouNarratives\Caterpillar\5\5yf1.cha` | 5; | 毛毛虫 | 3 |
| ZhouNarratives | `ZhouNarratives\Caterpillar\5\5yf1.cha` | 5; | 这 个 是 花的 | 5 |
| ZhouNarratives | `ZhouNarratives\Caterpillar\5\5yf1.cha` | 5; | 在 一 个 地球 表面 上 | 8 |
| ZhouNarratives | `ZhouNarratives\Caterpillar\5\5yf1.cha` | 5; | 有 很 多的 东西 | 6 |
| ZhouNarratives | `ZhouNarratives\Caterpillar\5\5yf1.cha` | 5; | 外 星球 | 3 |
| ZhouNarratives | `ZhouNarratives\Caterpillar\5\5yf1.cha` | 5; | 太阳 快 落 山 时 | 6 |
| ZhouNarratives | `ZhouNarratives\Caterpillar\5\5yf1.cha` | 5; | 它 看见 苹果 就 钻 进 苹果 里 | 11 |
| ZhouNarratives | `ZhouNarratives\Caterpillar\5\5yf1.cha` | 5; | 从 苹果 里 出来 了 | 7 |

## 4. 对项目语料扩充的具体建议

- `2-3岁`：儿童话轮应以 1-4 个词或 1-8 个汉字为主，允许重复、停顿、指代不明。
- `4-5岁`：可以写简单句，但要保留短答和片段式描述，不要全部写成完整书面句。
- `5-6岁`：共同讲述可以写连续事件，但 AI 要补时间、人物、地点和因果支架。
- `亲子共读`：多写角色、动作、地点和生活经验迁移。
- `共同讲述`：多写“然后”“后来”“因为”等叙事连接，但保留儿童表述不完整的情况。
- `日常问答`：多写兴趣跟随、玩具、食物、家人、天气等开放话题。
- `现实任务`：任务必须短、安全、家长可参与，不应要求儿童离开监护环境。

## 5. 已生成文件

- `analysis/childes_turns.csv`：所有解析出的话轮。
- `analysis/childes_file_summary.csv`：每个 `.cha` 文件的儿童话轮统计。
- `analysis/childes_summary.json`：按语料库聚合的统计结果。
- `analysis/childes_sample_rows.json`：抽样观察用的儿童话轮。