from types import SimpleNamespace

import pytest

from app.services.grading_strategies import (
    MultipleChoiceGradingStrategy,
    TrueFalseGradingStrategy,
    strategy_for,
)


def make_answer(question_type, selected_text, correct, option_question_id=7):
    option = None
    if selected_text is not None:
        option = SimpleNamespace(option_text=selected_text, is_correct=correct,
                                 question_id=option_question_id)
    return SimpleNamespace(question_id=7, selected_option=option,
                           question=SimpleNamespace(question_type=question_type))


def test_strategy_registry_selects_by_question_type():
    assert isinstance(strategy_for('MCQ'), MultipleChoiceGradingStrategy)
    assert isinstance(strategy_for('TRUE_FALSE'), TrueFalseGradingStrategy)


def test_mcq_strategy_uses_server_stored_option_correctness():
    strategy = strategy_for('MCQ')
    assert strategy.is_correct(make_answer('MCQ', 'Paris', True)) is True
    assert strategy.is_correct(make_answer('MCQ', 'Rome', False)) is False
    assert strategy.is_correct(make_answer('MCQ', None, False)) is False


def test_true_false_strategy_requires_a_valid_boolean_option():
    strategy = strategy_for('TRUE_FALSE')
    assert strategy.is_correct(make_answer('TRUE_FALSE', 'True', True)) is True
    assert strategy.is_correct(make_answer('TRUE_FALSE', 'False', True)) is True
    assert strategy.is_correct(make_answer('TRUE_FALSE', 'Maybe', True)) is False
    assert strategy.is_correct(make_answer('TRUE_FALSE', 'True', True, option_question_id=99)) is False


def test_unknown_question_type_fails_closed():
    with pytest.raises(ValueError, match='Unsupported question type'):
        strategy_for('ESSAY')
