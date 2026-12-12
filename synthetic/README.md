# Геометрия синтетических объектов

Модуль преобразует вырезанный предмет вместе с его маской и рассчитывает ограничивающий прямоугольник для COCO. Для работы нужен Python 3.10+ и Pillow (`pip install Pillow`).

```python
from PIL import Image
from synthetic import transform_object

item = transform_object(
    Image.open("object.png"), Image.open("mask.png"),
    angle=45, scale=0.8, position=(100, 120), canvas_size=(800, 600),
)
print(item.bbox)  # x, y, width, height на итоговом изображении
background = Image.open("box.jpg").convert("RGBA")
background.alpha_composite(item.image, dest=item.position)
```

Маска и изображение должны иметь одинаковый размер. Значения маски от 128 считаются предметом; порог можно изменить параметром `mask_threshold`. Угол задаётся в градусах против часовой стрелки. `position` — верхний левый угол холста после поворота, а не угол рамки предмета. Рамка вычисляется по маске и не включает тень. Если указан `canvas_size`, предмет должен целиком помещаться в кадре. Модуль не определяет материал, не проверяет качество маски и не формирует COCO-файл целиком.


Порядок подготовки синтетики и распределение работы описаны в [плане генерации](SYNTHETIC_DATA_PLAN.md).
