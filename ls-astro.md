#ls-astro.py
ROOT_DIR = Path(r'D:\AstroPhotography\Capture2
TARGET_KEYWORDS = ("OBJECT", "TARGET")
FITS_SUFFIXES = (".fits", ".fit", ".fts")

1. code structure: put main(args) as first function and each other function below it in order called
2. arguments
* -f --force create json file
* -o --object only return this object
3. json file structure dictionary
last_date_processed
telescopes: top directories under ROOT_DIR
objects: for each a list of telescopes and corresponding date directories and next level subdirectories having fits files with this object as target
4. if there exists a date directory > last_date_ process or --force create dictionary and store in ROOT_DIR as DSO-Objects.json
else read json file and continue processing
5. print list of all objects or if --object only that one
follow object with indented list of date directories and next level subdirectories that contain the object as a target
