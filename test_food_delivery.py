# test_food_delivery.py - runs the 10 test cases from the project document.
# Run with:  python test_food_delivery.py
import builtins
import contextlib
import io
import os
import tempfile

import food_delivery as fd


def run(func, *args):
    """Call func and return everything it printed."""
    buffer = io.StringIO()
    with contextlib.redirect_stdout(buffer):
        func(*args)
    return buffer.getvalue()


def with_input(answer, func, *args):
    original = builtins.input
    builtins.input = lambda prompt="": answer
    try:
        return run(func, *args)
    finally:
        builtins.input = original


def test_1_place_order():
    orders = fd.create_sample_orders()
    out = run(fd.place_order, orders, "Sam", "Pizza", 2, 300.0)
    assert len(orders) == 6 and orders[-1][0] == 1006
    assert "600.0" in out


def test_2_search_customer():
    out = run(fd.search_by_customer, fd.create_sample_orders(), "Priya")
    assert "Priya" in out and "Amit" not in out


def test_3_search_food():
    out = run(fd.search_by_food, fd.create_sample_orders(), "Biryani")
    assert "Biryani" in out and "Pizza" not in out


def test_4_update_status():
    orders = fd.create_sample_orders()
    with_input("1", fd.update_order_status, orders, 1003)
    assert orders[2][5] == "Preparing"


def test_5_cancel_placed():
    orders = fd.create_sample_orders()
    run(fd.cancel_order, orders, 1003)
    assert orders[2][5] == "Cancelled"


def test_6_cancel_out_for_delivery_rejected():
    orders = fd.create_sample_orders()
    out = run(fd.cancel_order, orders, 1004)
    assert orders[3][5] == "Out for Delivery"
    assert "Only Placed or Preparing" in out


def test_7_filter_delivered():
    out = run(fd.filter_by_status, fd.create_sample_orders(), "Delivered")
    assert "Amit" in out and "Arjun" in out and "Priya" not in out


def test_8_sort_by_total():
    orders = fd.create_sample_orders()
    orders.sort(key=lambda o: fd.calculate_order_total(o), reverse=True)
    assert orders[0][0] == 1003  # 2 x 220 = 440 is the highest


def test_9_zero_quantity_rejected():
    orders = fd.create_sample_orders()
    run(fd.place_order, orders, "Sam", "Pizza", 0, 300.0)
    assert len(orders) == 5


def test_10_non_numeric_id():
    out = with_input("abc", lambda: fd.read_integer("ID: "))
    assert "valid integer" in out


def test_extra_most_expensive():
    assert fd.find_most_expensive_order(fd.create_sample_orders())[0] == 1003
    assert fd.find_most_expensive_order([]) is None


def test_extra_invalid_transition():
    orders = fd.create_sample_orders()
    out = with_input("3", fd.update_order_status, orders, 1003)  # Placed -> Delivered
    assert "Invalid status transition" in out and orders[2][5] == "Placed"


def test_extra_save_and_load():
    folder = tempfile.mkdtemp()
    old = os.getcwd()
    os.chdir(folder)
    try:
        orders = fd.create_sample_orders()
        run(fd.save_orders, orders)
        assert fd.load_orders() == orders
    finally:
        os.chdir(old)


if __name__ == "__main__":
    tests = [name for name in dir() if name.startswith("test_")]
    failed = 0
    for name in tests:
        try:
            globals()[name]()
            print("PASS", name)
        except AssertionError:
            failed += 1
            print("FAIL", name)
    print(f"\n{len(tests) - failed}/{len(tests)} passed")
