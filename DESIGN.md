# Design Reasoning

The project uses a layered architecture to separate responsibilities.
The models module defines transaction data, validation checks input,
services handles budget calculations, storage manages JSON persistence,
and the CLI provides user interaction. This separation makes the
application easier to test, maintain, and extend.