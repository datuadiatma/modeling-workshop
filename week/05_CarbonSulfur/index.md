# Carbon and Sulfur Cycle Model
In this exercise we will reproduce the carbon and sulfur isotope box model from [Young et al. (2019)](../../_assets/Young_etal_2019.pdf), who used it to explain the paired positive δ¹³C and δ³⁴S excursions across the Llandovery–Wenlock boundary (early Silurian). This interval is associated with the Ireviken extinction event, when about 80% of conodont species went extinct. The model is small enough to write from scratch, and it shows how a short burst of organic carbon and pyrite burial can shift the isotopic composition of seawater.

:::{tip} Learning Objectives
By the end of this exercise you should be able to:
- write the mass balance and isotope mass balance equations for the marine DIC and sulfate reservoirs
- solve them with forward Euler in Python
:::

I recommend using a Jupyter Notebook for this exercise. If you don't have one installed
or don't remember how to use it, you can use a Google Colab Notebook by going to
[https://colab.research.google.com](https://colab.research.google.com) and 
click `New Notebook` to create an empty new Jupyter Notebook for this exercise.

:::{tip}
Depending on your goals, here are some recommendations on how to follow-along
and do the exercise.

1. If your goal is to **fully understand the Python scripts** and develop `a coding muscle memory`, I would type each line of codes manually, and try to understand what each line does.
2. If your goal is to **understand the big picture question** this paper is asking with a slight interest in exploring the model, you can copy paste each cell code into your Jupyter Notebook file.
3. If you are already in a *holiday spirit* (which is very understandable), I made this Google Colab file just for you, just click [here](https://colab.research.google.com/drive/1Qimra_M-T85w1xKTwJiYWyd-gc5O7akj), click `File`, and `Save copy in Drive` (you may need to login to your google account) 
:::