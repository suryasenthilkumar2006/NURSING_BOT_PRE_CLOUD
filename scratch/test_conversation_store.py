import sys
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from conversation_store import init_conversation_table, get_recent_history, store_message, clear_session_history
from db_connection import get_connection

print("1. Testing init_conversation_table...")
assert init_conversation_table() is True

print("2. Verifying nursing_documents is still 2937...")
conn = get_connection()
with conn.cursor() as cur:
    cur.execute("SELECT count(*) FROM nursing_documents;")
    cnt = cur.fetchone()[0]
    print(f" nursing_documents count: {cnt}")
    assert cnt == 2937
conn.close()

test_session = f"test-{uuid.uuid4()}"
print(f"3. Testing session operations for session: {test_session}")

# Store turn 1
assert store_message(test_session, "user", "What is B.Sc Nursing?") is True
assert store_message(test_session, "assistant", "B.Sc Nursing is a 4-year degree program.") is True

# Store turn 2
assert store_message(test_session, "user", "How many years does it take?") is True
assert store_message(test_session, "assistant", "It takes 4 years.") is True

history = get_recent_history(test_session, limit=10)
print(f"Retrieved history ({len(history)} items):")
for h in history:
    print(f" - [{h['role']}]: {h['content']}")

assert len(history) == 4
assert history[0]["content"] == "What is B.Sc Nursing?"
assert history[1]["content"] == "B.Sc Nursing is a 4-year degree program."
assert history[2]["content"] == "How many years does it take?"
assert history[3]["content"] == "It takes 4 years."

# Test limit behavior
hist_2 = get_recent_history(test_session, limit=2)
assert len(hist_2) == 2
assert hist_2[0]["content"] == "How many years does it take?"
assert hist_2[1]["content"] == "It takes 4 years."
print("Limit test passed.")

# Test session isolation
other_session = f"other-{uuid.uuid4()}"
other_hist = get_recent_history(other_session)
assert len(other_hist) == 0
print("Isolation test passed.")

# Clear test session
assert clear_session_history(test_session) is True
assert len(get_recent_history(test_session)) == 0
print("Clear session test passed.")

print("\nALL CONVERSATION STORE UNIT TESTS PASSED SUCCESSFULLY!")

