"""两窗口编辑练习。仅在隔离副本中运行和修改。"""


def save_title(current, opened, title):
    """返回新记录。current 是保存时的记录，opened 是窗口打开时的快照。"""
    return {**opened, "title": title.strip()}
