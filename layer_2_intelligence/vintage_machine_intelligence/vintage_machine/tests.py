
from pipelines import price_suggest

def test_price():
    out = price_suggest([40,50,60,45,70], "fair_price")
    assert out and out["list_price"] > 0

if __name__ == "__main__":
    test_price(); print("ok")
