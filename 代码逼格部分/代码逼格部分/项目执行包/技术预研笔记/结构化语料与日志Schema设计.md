# 结构化语料与日志 Schema 设计

## 1. 设计目标

为了支撑“语料 -> 特征 -> 策略 -> 报告 -> 长期画像”这条链路，需要把会话数据统一成稳定 schema。schema 的意义不只是为了存数据，更是为了让每个模块之间接口清晰。

## 2. 对象分层

当前将数据对象拆成五层：

1. `DialogueSample`
2. `DialogueTurn`
3. `FeatureSummary`
4. `StrategyDecision`
5. `ParentReport`

这五层刚好对应从输入到输出的整个链路。

## 3. 会话级 Schema

```json
{
  "session_id": "story_reading_001",
  "child_id": "child_demo_01",
  "age_group": "4-5岁",
  "scene": "亲子共读",
  "turns": [],
  "metadata": {}
}
```

### 字段说明

- `session_id`：单次互动唯一编号
- `child_id`：儿童匿名编号
- `age_group`：年龄段
- `scene`：场景标签
- `turns`：回合数组
- `metadata`：附加信息

## 4. 回合级 Schema

```json
{
  "speaker": "child",
  "text": "小兔子在睡觉。",
  "response_latency_sec": 1.2
}
```

### 字段说明

- `speaker`：说话角色，当前至少包含 `child` 和 `assistant`
- `text`：转写后的文本
- `response_latency_sec`：儿童应答时延

## 5. 特征级 Schema

```json
{
  "session_id": "story_reading_001",
  "age_group": "4-5岁",
  "scene": "亲子共读",
  "child_turn_count": 3,
  "avg_mlu": 5.33,
  "ttr": 0.69,
  "avg_latency_sec": 1.27,
  "detected_emotion": "平稳",
  "interest_words": ["小兔子", "树", "被子"],
  "ability_band": "扩展表达期",
  "risk_flags": []
}
```

### 作用

- 给策略模块提供统一输入。
- 给报告模块提供可读依据。
- 给长期画像提供结构化特征序列。

## 6. 策略级 Schema

```json
{
  "session_id": "story_reading_001",
  "main_strategy": "扩展复述 + 生活化追问",
  "prompt_style": "共读引导",
  "follow_up_goal": "把书中信息与儿童生活经验连接起来",
  "generated_reply": "...",
  "guardrails": []
}
```

### 作用

- 记录系统为何选择某种回应方式。
- 便于调试和答辩解释。
- 后续可作为实验比较中的中间变量。

## 7. 报告级 Schema

```json
{
  "session_id": "story_reading_001",
  "title": "story_reading_001 家长反馈报告",
  "summary": "...",
  "strengths": [],
  "concerns": [],
  "next_steps": []
}
```

### 作用

- 给家长输出结构化反馈。
- 给研究展示提供可读结果。

## 8. 日志组织方式

建议采用事件序列或 JSONL 方式：

```json
{
  "session": {...},
  "features": {...},
  "decision": {...},
  "report": {...}
}
```

这样做的优点是：

- 每次运行结果都可以独立保存。
- 便于后续按 session 聚合。
- 便于实验数据追踪。

## 9. Schema 设计原则

### 原则 1：输入输出分层

- 原始会话不要混入推断字段。
- 推断出的特征和策略应作为新对象保存。

### 原则 2：面向后续扩展

当前虽然还没接真实语音，但 schema 已经预留：

- 音频路径
- 家长介入标记
- 多轮历史

### 原则 3：便于 debug

每一层中间结果都可以单独落盘查看，这对于策略调试非常关键。

## 10. 后续扩展字段

### 会话级

- `audio_path`
- `device_id`
- `session_duration_sec`

### 特征级

- `pause_count`
- `repair_count`
- `caregiver_intervention_rate`

### 策略级

- `llm_model`
- `prompt_version`
- `fallback_used`

## 11. 结论

schema 的价值在于：它把项目从“想法和讲稿”变成了“模块接口和中间对象”。只要 schema 稳定，后续换数据、换模型、换设备，整体链路都更容易继续推进。
