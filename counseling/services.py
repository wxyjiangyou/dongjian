"""
规则版心理疏导：根据关键词与用户错题情况返回助手回复。
接口 generate_reply(user, message_text) -> (reply_text, mood_label)
便于后续替换为大模型 API。
"""
from django.db.models import Count

from questions.models import QuestionImage


# 情绪关键词 -> (回复脚本, mood_label)
REPLIES = {
    "焦虑": (
        "听起来你最近有些焦虑，这很常见，尤其是备考的时候。"
        "可以试着先停一下，做几次深呼吸，或者喝口水。"
        "把「要做完所有事」换成「先做眼前这一件」，压力会小很多。"
        "如果愿意，可以具体说说是什么最让你担心，我们一起拆成小步骤。",
        "焦虑",
    ),
    "紧张": (
        "紧张说明你在意这件事，这本身不是坏事。"
        "可以试试：把复习内容按「已经会 / 还不太熟」分两类，先巩固不太熟的，会更有掌控感。"
        "考前睡好、吃好，比多熬一小时更重要。",
        "焦虑",
    ),
    "拖延": (
        "拖延很多时候是因为任务太大、不知道从哪下手。"
        "试试「只做 5 分钟」：定个闹钟，只学 5 分钟，到点可以停。往往开始了就会继续。"
        "把「必须做完」改成「先开个头」，会轻松很多。",
        "拖延",
    ),
    "学不进去": (
        "学不进去的时候硬撑效果往往不好。"
        "可以休息 10 分钟，走动一下、看看窗外，再回来从最简单的一道题或一页书开始。"
        "状态不好时少学一点但真的学进去，比长时间耗着更有用。",
        "疲惫",
    ),
    "累": (
        "累了就允许自己歇一歇。短时间休息不会毁掉计划，反而能提高后面的效率。"
        "喝点水、伸个懒腰，或者闭眼几分钟，再决定是继续学还是今天先到这里。",
        "疲惫",
    ),
    "自我否定": (
        "偶尔觉得自己「不行」很正常，但别把一时的感觉当成结论。"
        "你已经在做题、在整理错题，这就是在进步。可以想想：上次有一道题搞懂了、上一次复习坚持下来了，都是证据。"
        "我们一步步来，不跟别人比，只跟昨天的自己比。",
        "自我否定",
    ),
    "考不好": (
        "担心考不好说明你在乎，但预测「考不好」会加重焦虑。"
        "把注意力放在「今天能多做对一道题、多搞懂一个点」上，比想结果更有用。"
        "考前的努力和错题本都是在给考试攒底气。",
        "考试压力",
    ),
    "考试": (
        "考试临近时容易压力大，这很正常。"
        "建议：把剩余时间按天拆分，每天只安排「能完成」的量，留一点缓冲；优先复习错题本里常错的类型。"
        "你已经在用错题本了，这就是在有针对性地补弱项。",
        "考试压力",
    ),
}


def get_question_stats_for_user(user):
    """返回该用户错题按标签的统计，用于个性化建议。"""
    rows = (
        QuestionImage.objects.filter(user=user)
        .values("tags__name")
        .annotate(count=Count("id"))
        .filter(tags__name__isnull=False)
        .order_by("-count")[:5]
    )
    return [(r["tags__name"], r["count"]) for r in rows]


def generate_reply(user, message_text: str) -> tuple[str, str]:
    """
    根据用户输入和其错题情况生成助手回复。
    返回 (回复正文, mood_label)。
    """
    text = (message_text or "").strip()
    mood_label = ""

    # 1) 关键词匹配
    for keyword, (reply, label) in REPLIES.items():
        if keyword in text:
            mood_label = label
            # 2) 若有关键词，可追加个性化错题建议
            stats = get_question_stats_for_user(user)
            if stats:
                top_tag, count = stats[0]
                extra = (
                    f"另外注意到你最近在「{top_tag}」相关错题比较多（{count} 题），"
                    "可以抽时间专门复习一下这个知识点，会更有底气。"
                )
                return (reply + " " + extra, mood_label)
            return (reply, mood_label)

    # 3) 默认回复 + 可选错题提示
    stats = get_question_stats_for_user(user)
    if stats:
        top_tag, count = stats[0]
        default = (
            "谢谢你的分享。如果你愿意，可以具体说说最近是学习上的困难多，还是情绪上的压力大？"
            f"顺便提醒：你「{top_tag}」的错题有 {count} 题，有空可以到错题本里集中复习一下。"
        )
    else:
        default = (
            "谢谢你的分享。如果你愿意，可以具体说说最近是学习上的困难多，还是情绪上的压力大？"
            "我也可以根据你的错题本情况，帮你做一点复习建议。"
        )
    return (default, mood_label)
