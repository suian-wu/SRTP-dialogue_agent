# 窦宇浩第 1-2 周工作总结

时间：2026.5.12 - 2026.5.25  
任务来源：项目详细执行计划中“扩充语料库”阶段，窦宇浩负责从论文附录和公开数据集中收集真实儿童语料样例，重点参考 CHILDES 中文普通话子集，提取 2-6 岁儿童对话片段的表达特征。

## 1. 已完成工作

### 1.1 CHILDES 中文语料来源调研

已整理 CHILDES/TalkBank 中文语料入口和优先关注数据集，形成文档：

```text
docs/child_corpus_sources.md
```

重点关注：

- `LiReading`：阅读/共读相关语料，适合参考亲子共读。
- `Tong`：低龄儿童自然互动语料，适合参考 2-3 岁日常表达。
- `ZhouNarratives`：叙事任务语料，适合参考共同讲述。

### 1.2 实际下载并解析真实语料

已通过 TalkBank 下载 3 个语料包：

```text
feishu/week1-2/LiReading.zip
feishu/week1-2/Tong.zip
feishu/week1-2/ZhouNarratives.zip
```

解压后共得到：

- 472 个 `.cha` 文件
- 129433 个总话轮
- 约 42728 个目标儿童话轮

分析输出目录：

```text
feishu/week1-2/analysis/
```

生成文件：

- `childes_turns.csv`
- `childes_file_summary.csv`
- `childes_summary.json`
- `childes_sample_rows.json`
- `childes_observation_report.md`

### 1.3 统计结果

| 语料库 | 文件数 | 总话轮 | 儿童话轮 | 儿童平均长度 | 儿童中位长度 | P90长度 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| LiReading | 214 | 76779 | 22609 | 5.17 | 4 | 11 |
| Tong | 22 | 33007 | 10129 | 4.24 | 4 | 8 |
| ZhouNarratives | 236 | 19647 | 9990 | 7.85 | 7 | 14 |

说明：长度是清洗后中文字符数近似值，不等同于严格 MLU。后续可以结合 jieba 分词和 CHAT 标注进一步计算更精确的 MLU。

### 1.4 MLU/TTR 分词统计

已进一步使用 `jieba` 对目标儿童话轮进行中文分词，生成 MLU/TTR 统计：

```text
feishu/week1-2/analysis/childes_mlu_ttr_by_group.csv
feishu/week1-2/analysis/childes_mlu_ttr_summary.md
feishu/week1-2/analysis/childes_top_words_by_group.csv
```

统计口径：

- MLU：保留全部中文 token，反映儿童话轮整体长度。
- 内容词 MLU：去除常见停用词后统计，反映实词表达量。
- 词汇 TTR：不重复内容词 / 内容词总数。

关键结果：

| 语料库 | 年龄段 | 平均MLU | 中位MLU | P90 | 内容词MLU |
| --- | --- | ---: | ---: | ---: | ---: |
| Tong | 2-3岁 | 3.63 | 3.0 | 7.0 | 1.9 |
| LiReading | 2-3岁 | 3.08 | 2.0 | 6.0 | 1.76 |
| LiReading | 4-5岁 | 3.77 | 3.0 | 8.0 | 2.16 |
| LiReading | 5-6岁 | 4.39 | 4.0 | 9.0 | 2.52 |
| ZhouNarratives | 4-5岁 | 5.83 | 5.0 | 11.0 | 3.53 |
| ZhouNarratives | 5-6岁 | 7.35 | 7.0 | 13.0 | 4.74 |

### 1.5 形成语料编写和标注规范

已整理面向团队扩写语料的规范：

```text
docs/child_dialogue_annotation_guideline.md
```

内容包括：

- 2-3 岁、4-5 岁、5-6 岁儿童表达特征。
- 亲子共读、共同讲述、日常问答、现实任务四类场景规范。
- 积极、平稳、犹豫、需要安抚、抗拒五类情绪标签标准。
- `ideal_next_reply` 标注建议。
- 可直接扩写的 JSONL 样例骨架。

### 1.6 补充项目可用种子语料

已补充 12 条合成种子语料：

```text
data/corpus/dou_seed_dialogues.jsonl
```

覆盖情况：

- 年龄段：2-3 岁、4-5 岁、5-6 岁各 4 条。
- 场景：亲子共读、共同讲述、日常问答、现实任务。
- 情绪：积极、平稳、犹豫、需要安抚。
- 每条均包含 `ideal_next_reply` 和 `target_ability_band`。

### 1.7 编写 CHAT 解析脚本

已提供后续复用脚本：

```text
scripts/extract_childes_chat.py
```

用途：从 CHILDES `.cha` 文件中提取说话人、年龄和话轮文本，导出 JSONL，便于后续分析。

同时新增 MLU/TTR 分析脚本：

```text
scripts/analyze_childes_mlu_ttr.py
```

用途：从 `childes_turns.csv` 自动生成分组 MLU、TTR、分位数和高频词统计。

## 2. 关键发现

### 2.1 儿童真实话轮普遍较短

`Tong` 和 `LiReading` 的儿童话轮中位长度都约为 4 个汉字。即使在阅读场景中，儿童也经常只给出短答、关键词或片段式描述。因此系统不应默认儿童能稳定回答长开放问题。

### 2.2 叙事任务更长，但仍需要支架

`ZhouNarratives` 的儿童话轮平均长度约 7.85，中位长度约 7，明显长于自然互动和阅读场景。这支持项目中“共同讲述”场景使用叙事支架和因果追问。

### 2.3 当前策略分层基本合理

真实语料统计支持当前策略中的句长控制：

- 2-3 岁：二选一、短句、复述。
- 4-5 岁：扩展复述、生活化追问。
- 5-6 岁：共同讲述中可加入时间、人物、地点、因果支架。

### 2.4 策略参数建议已形成

已基于 MLU/TTR 统计补充策略参数建议：

```text
docs/strategy_parameter_recommendations_from_childes.md
```

核心建议：

- L1/L2 的 `max_sentence_length: 5` 基本合理。
- L3 的 `max_sentence_length: 8` 基本合理。
- L4 的 `max_sentence_length: 12` 基本合理，共同讲述场景可放宽到 15。
- 当前会话 `avg_mlu < 3` 时应优先降低问题难度。
- `avg_mlu >= 5` 且场景为共同讲述时，可启用叙事支架。
- `avg_latency_sec >= 2.5` 或出现犹豫词时，应优先二选一提示，而不是只看 MLU 升级问题难度。

## 3. 对后续工作的建议

1. 吴敏熙扩写语料时，可以优先参考 `child_dialogue_annotation_guideline.md`，先扩到 60 条。
2. 吴奂瑜升级特征提取时，可以用 `childes_turns.csv` 验证分词、话轮长度和儿童表达短句比例。
3. 窦宇浩后续做 ASR 容错时，可以继续从 `.cha` 文件中整理重复、停顿、修正、成人重问等现象。
4. 不建议把 CHILDES 原始话轮直接公开并入项目主语料；项目语料应使用改写后的合成样例。
