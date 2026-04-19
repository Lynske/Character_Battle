from .base_buff import BaseBuff


class MarkBuff(BaseBuff):
    """
    死亡标记状态
    
    当【死亡标记】3层时，1秒后清空标记对象的所有血量
    """
    
    def __init__(self, stacks: int = 1, duration: float = 999999):
        super().__init__(
            name="mark",
            duration=duration,
            buff_type="mark",
            category="neutral",
            can_stack=True,
            max_stacks=3
        )
        self.stacks = stacks
    
    def on_apply(self, entity):
        pass
    
    def get_description(self) -> str:
        return f"【死亡标记{self.stacks}】当【死亡标记】3层时，1秒后清空标记对象的所有血量"
