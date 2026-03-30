
import datetime
from django.utils import timezone
from .models import QuestionImage


def calculate_next_review_time(question_image):

    now = timezone.now()

    intervals_learning = [0, 1, 3, 7, 14]
    intervals_mastered = [0, 3, 10, 30, 90]

    if question_image.status == 'learning':
        # 使用 'learning' 的间隔表
        intervals = intervals_learning
    elif question_image.status == 'mastered':
        # 使用 'mastered' 的间隔表
        intervals = intervals_mastered
    else:
        # 如果不是这两个状态，则不进行调度，返回 None
        return None

    # 获取当前的复习次数，如果为 None 则默认为 0
    current_review_count = question_image.review_count or 0

    # 计算下一个复习次数对应的索引
    next_review_index = current_review_count + 1

    # 如果复习次数超出了预设的间隔表，则固定为最后两个间隔的平均值
    if next_review_index >= len(intervals):
        # 使用倒数第一个和第二个间隔的平均值作为固定周期
        fixed_interval_days = (intervals[-1] - intervals[-2]) if len(intervals) > 1 else intervals[-1]
        next_review_date = now.date() + datetime.timedelta(days=fixed_interval_days)
    else:
        # 使用间隔表中对应的天数
        days_to_add = intervals[next_review_index]
        next_review_date = now.date() + datetime.timedelta(days=days_to_add)

    # 将日期转换为当天的午夜（00:00:00）并返回 timezone-aware 的 datetime 对象
    next_review_datetime = timezone.make_aware(datetime.datetime.combine(next_review_date, datetime.time.min))

    return next_review_datetime


def update_question_for_review(question_image):
    question_image.review_count = (question_image.review_count or 0) + 1

    # 更新最后复习时间为当前时间
    question_image.last_reviewed_at = timezone.now()

    # 计算下一次复习时间
    next_review_time = calculate_next_review_time(question_image)
    if next_review_time:
        question_image.next_review_at = next_review_time
    else:
        # 如果无法计算（例如状态为 'new'），则将下次复习时间设为 None
        question_image.next_review_at = None

    # 保存更改到数据库
    question_image.save(update_fields=['review_count', 'last_reviewed_at', 'next_review_at'])