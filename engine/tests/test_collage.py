import io

from conftest import ASSESSMENT, PLAIN, READING
from PIL import Image
from test_pipeline import sent

from damage_estimator import photos
from damage_estimator.listing_source import from_folder
from damage_estimator.model import get_model
from damage_estimator.pipeline import run_one


def test_the_collage_is_added_to_the_separate_photos(gemini, make_car):
    gemini.answers = [READING, ASSESSMENT]
    car = from_folder(make_car(photos=10))
    run_one(car, get_model(), with_collage=True, **PLAIN)
    assert [sent(r)[1] for r in gemini.requests] == [11, 11]  # 10 photos and the collage
    assert "Photo 10:" in sent(gemini.requests[0])[0] and "side by side" in sent(gemini.requests[1])[0]
    url = photos.collage(car["photos"])[1]["image_url"]["url"]
    sheet = Image.open(io.BytesIO(photos.base64.b64decode(url.split(",")[1])))
    assert sheet.size == (3072, 1728)  # 4 columns, 3 rows
    assert sheet.getpixel((600, 300))[0] > 150 and sheet.getpixel((3000, 1700)) == (255, 255, 255)  # photo, empty place
