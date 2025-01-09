# Restaurant Data Extraction

The code in this project scrapes restaurant data using the Google Places API. 

## Setting up your virtual environment
To run the scraper, you will need to set up a python environment with the required dependencies. Open the folder containing this Github project in Visual Studio code. Once it is open, open a new terminal by going to `Terminal > New Terminal`. Next, set up a virtual environment within the top-level directory of this project.

```bash
python3 -m venv .env
```

Visual Studio Code will detect the virtual environment and a pop-up on the lower-right corner will ask you if you wish to activate it. If not, you can activate it manually on Mac/Linux:

```bash
source .env/bin/activate
```

and on Windows:

```PowerShell
.env\Scripts\activate
```

You can install the project dependencies in the virtual environment on Mac/Linux:

```bash
.env/bin/pip install -r requirements.txt
```

and on Windows:

```PowerShell
.env\Scripts\pip.exe install -r requirements.txt
```
