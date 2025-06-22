@echo off

set commands=("python" "pip" "black" "flake8")

for %%c in %commands% do (
    where %%c >nul 2>&1 || (
        echo %%c command not found!
        exit /b 1
    )
)
