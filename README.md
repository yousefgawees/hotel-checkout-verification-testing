# Hotel Checkout: Verification and Testing

A software verification and validation project that tests the billing and checkout logic of a Java hotel management system using **JUnit 5**, **mutation testing** and **Selenium IDE**.

Built by a team of three for a university Software Verification and Validation course.

## What it does

- **Unit under test:** `BlueScapeCore.checkout`, billing and room-release logic extracted from an open-source console hotel system so it can be tested in isolation.
- **Unit tests:** 8 JUnit 5 tests derived from input partitions and boundary values. They cover valid orders, menu edges, invalid room types, invalid items, null input and confirmation characters.
- **Mutation testing:** a Python script compiles 12 single-change mutants (arithmetic, constant, logical, relational, loop-boundary and off-by-one) and reruns the test bodies against each one.
- **UI automation:** a Selenium IDE suite of 3 login tests covering basic assertions, conditional flow, and a data-driven loop with counters.

## Results

| Check | Result |
| --- | --- |
| JUnit | 8 of 8 tests pass |
| Mutation testing | 11 of 12 mutants killed; the survivor is equivalent, so the adjusted score is 100% |

These figures apply to the extracted unit and this set of mutants, not to the whole hotel system. The mutation results in `evidence/` come from the script's default plain-Java harness, which reuses the JUnit test bodies.

## Defects the tests document

The tests capture existing behaviour of the original logic rather than fixing it. An unknown food item is accepted with price 0 and then crashes the bill with `ArrayIndexOutOfBoundsException`.

## Tech

Java 17, JUnit 5.11, Maven, JaCoCo, Python 3, Selenium IDE.

## How to run

**Unit tests and coverage**, with JDK 17 or newer and Maven:

```bash
mvn clean test
```

The coverage report is written to `target/site/jacoco/index.html`. On very recent JDKs, JaCoCo 0.8.12 may print instrumentation warnings while the tests still pass. Use JDK 17 or 21 to avoid them.

**Mutation testing**, with Python 3 and a JDK on the `PATH`:

```bash
python tools/mutate.py
```

**Selenium:** open `selenium/login.side` in Selenium IDE and run the *Login suite*. It targets the public practice site [practicetestautomation.com](https://practicetestautomation.com/practice-test-login/), and the credentials in the file are that site's published demo values.

## Project structure

```text
src/        unit under test
test/       JUnit 5 tests
tools/      mutation testing script
selenium/   Selenium IDE project
evidence/   recorded mutation results
```

## Credits

The checkout logic is adapted from [Hotel-Management-Project-Java](https://github.com/shouryaj98/Hotel-Management-Project-Java) by Shourya Jaiswal, used under the MIT License (see `THIRD_PARTY_LICENSE`).
