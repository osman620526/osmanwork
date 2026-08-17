# TODO - Questions 單元測試建立

## 步驟

- [x] 分析 questions.py 原始碼與現有測試覆蓋情況
- [x] 確認計畫並獲得使用者批准
- [x] 在 `tests/test_models_questions_pytest.py` 新增 6 個邊界測試
  - [x] test_get_all_questions_empty_db_returns_empty_list
  - [x] test_get_question_set_with_less_than_35_questions_returns_all
  - [x] test_get_question_set_with_session_no_rows_returns_empty_list
  - [x] test_get_question_detail_with_none_correct_letter_returns_minus_one
  - [x] test_get_question_detail_with_empty_correct_letter_returns_minus_one
  - [x] test_get_question_detail_with_invalid_correct_letter_returns_minus_one
- [x] 執行 `pytest tests/test_models_questions_pytest.py -v` — 12 passed ✓

