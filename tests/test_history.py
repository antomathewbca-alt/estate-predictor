
from modules.history import (
    init_db,
    save_prediction,
    read_history
)


def test_user_history(tmp_path):

    db = tmp_path / "test.db"

    init_db(db)

    save_prediction(
        "Kerala", "Vagamon",
        "Built-up Area",
        1200, 2, 2, 1, 65.5,
        user_id=1,
        db_path=db
    )

    assert len(read_history(1, db)) == 1
    assert read_history(2, db).empty

