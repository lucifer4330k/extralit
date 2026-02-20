import pytest
from uuid import uuid4
from extralit_server.api.schemas.v1.suggestions import SuggestionCreate
from extralit_server.validators.suggestions import SuggestionCreateValidator
from extralit_server.errors.future import UnprocessableEntityError

class TestSuggestionCreateValidator:

    def test_validate_value_and_score_cardinality_single_value_single_score(self):
        """Test validation with single value and single score (valid)."""
        suggestion = SuggestionCreate(
            question_id=uuid4(),
            value=1,  # RatingQuestionResponseValue (StrictInt)
            score=0.5
        )
        # Should not raise exception
        SuggestionCreateValidator._validate_value_and_score_cardinality(suggestion)

    def test_validate_value_and_score_cardinality_single_value_no_score(self):
        """Test validation with single value and no score (valid)."""
        suggestion = SuggestionCreate(
            question_id=uuid4(),
            value=1,
            score=None
        )
        # Should not raise exception
        SuggestionCreateValidator._validate_value_and_score_cardinality(suggestion)

    def test_validate_value_and_score_cardinality_list_value_list_score(self):
        """Test validation with list value and list score (valid)."""
        suggestion = SuggestionCreate(
            question_id=uuid4(),
            value=["label1"],  # MultiLabelSelectionQuestionResponseValue
            score=[0.5]
        )
        # Should not raise exception
        SuggestionCreateValidator._validate_value_and_score_cardinality(suggestion)

    def test_validate_value_and_score_cardinality_list_value_no_score(self):
        """Test validation with list value and no score (valid)."""
        suggestion = SuggestionCreate(
            question_id=uuid4(),
            value=["label1"],
            score=None
        )
        # Should not raise exception
        SuggestionCreateValidator._validate_value_and_score_cardinality(suggestion)

    def test_validate_value_and_score_cardinality_single_value_list_score_error(self):
        """Test validation with single value and list score (invalid)."""
        suggestion = SuggestionCreate(
            question_id=uuid4(),
            value=1,
            score=[0.5]
        )
        with pytest.raises(UnprocessableEntityError) as exc_info:
            SuggestionCreateValidator._validate_value_and_score_cardinality(suggestion)

        assert str(exc_info.value) == "a list of score values is not allowed for a suggestion with a single value"

    def test_validate_value_and_score_cardinality_list_value_single_score_error(self):
        """Test validation with list value and single score (invalid)."""
        suggestion = SuggestionCreate(
            question_id=uuid4(),
            value=["label1"],
            score=0.5
        )
        with pytest.raises(UnprocessableEntityError) as exc_info:
            SuggestionCreateValidator._validate_value_and_score_cardinality(suggestion)

        assert str(exc_info.value) == "a single score value is not allowed for a suggestion with a multiple items value"
