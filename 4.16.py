from langflow.custom import CustomComponent
from langflow.io import Output, MessageInput
from langflow.schema.message import Message # 导入消息对象
import jieba

class ChildLanguageAnalyzer(CustomComponent):
    display_name = "儿童语言特征分析器"
    description = "计算MLU，并输出兼容的 Message 对象。"

    def build_config(self):
        return {
            "input_value": {
                "display_name": "儿童输入文本",
                "input_types": ["Message", "str"],
            },
        }

    # 修改返回类型定义为 Message
    def build(self, input_value: Message) -> Message:
        # 1. 提取文字
        content = ""
        if isinstance(input_value, str):
            content = input_value
        elif hasattr(input_value, 'text'):
            content = str(input_value.text)
        else:
            content = str(input_value)

        # 2. 逻辑处理
        if not content or content.strip() == "":
            strategy = "low_age_strategy"
        else:
            try:
                words = list(jieba.cut(content))
                mlu = len(words)
                strategy = "low_age_strategy" if mlu < 3 else "high_age_strategy"
                self.log(f"MLU分析: {mlu} -> {strategy}")
            except:
                strategy = "low_age_strategy"

        # 3. 【关键修改】将字符串包装成 Message 对象返回
        # 这样它的输出点就会变成和 Chat Input 一样的类型
        return Message(text=strategy)