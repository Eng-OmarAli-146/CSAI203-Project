"""Question-type strategies used by server-side attempt grading."""
from abc import ABC, abstractmethod


class GradingStrategy(ABC):
    @abstractmethod
    def is_correct(self, answer):
        """Return whether the stored selected option is correct for an answer."""
        raise NotImplementedError


class MultipleChoiceGradingStrategy(GradingStrategy):
    def is_correct(self, answer):
        option = answer.selected_option
        return bool(option is not None
                    and option.question_id == answer.question_id
                    and option.is_correct)


class TrueFalseGradingStrategy(GradingStrategy):
    def is_correct(self, answer):
        option = answer.selected_option
        return bool(option is not None
                    and option.question_id == answer.question_id
                    and option.option_text in ('True', 'False')
                    and option.is_correct)


_STRATEGIES = {
    'MCQ': MultipleChoiceGradingStrategy(),
    'TRUE_FALSE': TrueFalseGradingStrategy(),
}


def strategy_for(question_type):
    """Resolve a grading algorithm without branching inside GradingService."""
    try:
        return _STRATEGIES[question_type]
    except KeyError:
        raise ValueError('Unsupported question type for grading: ' + str(question_type))
