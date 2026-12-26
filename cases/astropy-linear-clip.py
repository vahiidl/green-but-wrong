# Fix: https://github.com/astropy/astropy/pull/17943
# astropy affected: 7.0.1 | repaired: 7.0.2
# Wrong value: 1.5
# uv run --python 3.12 --with astropy==7.0.1 --with numpy==2.2.0 --with pytest pytest astropy-linear-clip.py
# uv run --python 3.12 --with astropy==7.0.2 --with numpy==2.2.0 --with pytest pytest astropy-linear-clip.py

from astropy.visualization import LinearStretch


def test_linear_stretch_clips_transformed_pixels():
    """A clipped stretch keeps normalized intensities in the display range."""
    # Doubling 3/4 gives 3/2, capped at 1.
    assert LinearStretch(slope=2)([0.75], clip=True)[0] == 1

    # These binary fractions, products and sums are exact.
    pixels = [0.0, 0.5, 1.0]
    for slope, offset in [(0.5, -0.25), (1, 0.25), (2, -0.25)]:
        stretch = LinearStretch(slope=slope, intercept=offset)
        expected = [min(1, max(0, slope * p + offset)) for p in pixels]
        assert list(stretch(pixels, clip=True)) == expected
