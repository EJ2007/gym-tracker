*** Settings ***
Library    ../../units.py

*** Test Cases ***
Convert Kilograms To Pounds
    ${result}=   Kg To Pounds    10
    Should Be Equal As Numbers    ${result}    ${22.0462}

Convert Pounds To Kilograms
    ${result}=   Pounds To Kg    22.0462
    Should Be Equal As Numbers   ${result}    ${10}