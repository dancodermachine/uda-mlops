# Production Ready Code
## 1. Catching Errors
In `try/except` blocks, it’s best practice to catch the specific error you expect. Handle exceptions gracefully by identifying the exact issue and using that precise error type within your `try/except` structure.
```python
def read_data(file_path):
    try:
        ...
    except FileNotFoundError:
        # do something else
        # log error
        # let user know something went wrong
```
* [Python Tutorial](https://docs.python.org/3/tutorial/errors.html)

## 2. Testing
Data scientists need the skills to properly prepare their code for real industry environments. Testing helps catch errors and faulty conclusions before they cause major issues.

A lack of testing is a common complaint among software developers collaborating with data scientists.

**Test-Driven Development** involves writing tests before developing the code for a task.

A **unit test** checks a small, focused piece of code, usually a single function. Passing unit tests alone isn’t enough to ensure a program works correctly. To confirm that all parts of the program interact properly and transfer data as expected, we use **integration tests**.

By writing tests for data preprocessing steps, feature engineering, model training, and evaluation metrics, data scientists can validate the behavior of their code and catch potential errors early in the development process.

Overall, we want to test our functions in a way that is both repeatable and automated.

![testing](imgs/testing.jpeg)

### 3. PyTest
`pip install -U pytest`

* Create a test file with `test_`.
* Define unit tests functions that start with `test_` inside the test file.
* Enter `pytest` into your terminal in the direction of your test file and it detects these tests for you.
`test_` is a default, if you wish to change this, you can learn how in this `pytest` [configuration](https://docs.pytest.org/en/latest/example/pythoncollection.html).

Run the test: `python -m pytest [FILE NAME]`

* [YouTube Video](https://www.youtube.com/watch?v=FxSsnHeWQBY)
* [OpenAI Errors](https://platform.openai.com/docs/guides/error-codes)

### 4. Pytest Fixture
A **fixture** in `pytest` is a reusable, pre-configured resource that your tests can ask for simply by naming it as a function parameter.

**Fixture** helps write better and more maintanable tests by:
* Writing parameterized test methods where you can pass arguments to test functions.
* Reusing setup or context code across multiple tests methods, avoiding repetition.
* Managing test dependencies and creating modular, composable test setups.
* Handling setup and teardown logic automatically.

Fixtures are defined by using the `@pytest.fixture` decorator placed above functions that provide setup data, test context, or resources.

Examples of things fixtures typically provide:
* A file path
* A database connection
* Test data
* A temporary direction
* A mock object
* A configured environment

`isinstance` is a way to check our data types.

#### 4.1 Concepts
#### 4.1.1 Fixture Injection
A **fixture injection** is the mechanism by which `pytest` automatically provides those fixtures to the tests that request them.`PyTest` recognises when a test parameter matches a fixture name and calls the fixture function. You should not call fixtures directly as a functions.

Don't:
```python
path_value = path()   # ❌ Wrong — do NOT call the fixture function yourself
```
Instead:
```python
def test_import_data(path):   # pytest injects the fixture here
    df = import_data(path)
```
#### 4.1.2 Fixture Scopes
Choosing the right scope affects:
* Test speed: Expensive features run fewer times with larger scopes.
* Test isolation:
    - Small scope (`function`) -> maximally isolates tests
    - Large scope (`session`) -> shared state, more risk of interference.
* Resource cleanup: Scopes determine when `yield`- based teardown runs. 

| Scope     | Description                                       |
|-----------|---------------------------------------------------|
| `function` (default) | Run once per test function                 |
| `class`   | Run once per test class                           |
| `module`  | Run once per test module (file)                   |
| `package` | Run once per test package                         |
| `session` | Run once per test session (entire pytest run)     |

#### 4.1.3 Setup & Teardown
1. Setup: everything before `yield`. This is the code that prepares everything the test needs. Examples:
    - Creating a temporary file
    - Connecting to a database
    - Opening a network connection
    - Populating test data
    - Initialising an object
2. Teardown: everything after `yield`. This is the cleanup code that runs after the test is done.
    - Files are deleted.
    - Connections are closed.
    - Memory or resources are freed.
    - The environment returns to a clean state.
3. Summary:
    - Step 1: Runs the setup.
    - Step 2: Passes the yielded value into the test.
    - Step 3: Waits for the test to finish.
    - Step 4: Runs the teardown.

```python
@pytest.fixture
def temp_file():
    """Create a temporary file for testing."""
    # Setup
    file = open("temp.txt", "w")
    file.write("test data")
    file.close()
    
    # Provide the resource to the test
    yield "temp.txt"
    
    # Teardown (cleanup)
    import os
    os.remove("temp.txt")
```
#### 4.2 Parammeterized Fixtures
Fixtures can be parameterized to run tests multiple times with different inputs. This is done using the `params` argument:
```python
@pytest.fixture(scope="module", params=[
    "./data/bank_data.csv",
    "./data/hospital_data.csv",
    "./data/retail_data.csv"
])

def data_path(request):
    """
    Parameterized fixture that provides different data file paths.
    Tests using this fixture will run once for each parameter.
    """
    return request.param

def test_import_data(data_path):
    """This test will run 3 times, once for each data file."""
    df = import_data(data_path)
    assert df.shape[0] > 0
    assert df.shape[1] > 0
```
When you run this test, `pytest` will execute `test_import_data` three times - one for each path in the `params` list. 

The `request` object is a special fixture that provides information about the requesting test:
* `request.param`: Access the current paramater value in a parameterized fixture.
* `request.fixturename`: Name of the fixture.
* `request.scope`: Scope of the fixture.
* `request.node`: Information about the test node.  

#### 4.3 Advanced Fixture Patterns
##### 4.3.1 Fixtures Depending on Other Fixtures
Fixtures can use other fixtures, creating a dependency chain:
```python
@pytest.fixture
def database_url():
    """Provide the database URL."""
    return "postgresql://localhost/testdb"

@pytest.fixture
def database_connection(database_url):
    """Create a database connection using the URL fixture."""
    conn = create_connection(database_url)
    yield conn
    conn.close()

@pytest.fixture
def user_repository(database_connection):
    """Create a user repository with the database connection."""
    return UserRepository(database_connection)

def test_user_creation(user_repository):
    """Test user creation using the repository fixture."""
    user = user_repository.create_user("john@example.com")
    assert user.email == "john@example.com"
```

##### 4.3.2 Fixtures Factories
Create fixtures that return factory functions for more flexibility:
```python
@pytest.fixture
def make_user():
    """Factory fixture for creating test users."""
    users = []
    
    def _make_user(name, email):
        user = User(name=name, email=email)
        users.append(user)
        return user
    
    yield _make_user
    
    # Cleanup all created users
    for user in users:
        user.delete()

def test_multiple_users(make_user):
    """Create multiple users in a single test."""
    user1 = make_user("Alice", "alice@example.com")
    user2 = make_user("Bob", "bob@example.com")
    assert user1.name == "Alice"
    assert user2.name == "Bob"
```

##### 4.3.3 Autouse Fixtures
Fixtures can run automatically for all tests without being explicitly requested.

Autouse fixtures are great for global behaviour that should always happen, such as:
* Test wide logging.
* Global environment variables: Setting/resetting them before/after tests.
* Temporary directories: Ensuring clean filesystem state.
* Mocking environment behaviour: e.g., forcing all tests to use a fake API.
* Database transactions: Start transaction -> run test -> rollback.
* Disabling network calls: Automatically applied to all tests.


`@pytest.fixture(autouse=True)`: Run this fixture for every test in this scope, even if the test does not list it as a function argument. Default scope is `function` but you can change it by doing this: `@pytest.fixture(autouse=True, scope="function")`

Don't ❌:
```python
def test_something(setup_logging):
    ...
```
Do ✅:
```python
@pytest.fixture(autouse=True)
def setup_logging():
    """Configure logging for all tests automatically."""
    logging.basicConfig(level=logging.DEBUG)
    yield
    logging.shutdown()
```
##### 4.3.4 Conditional Fixtures with Parametrization
**Marks** are labels you attach to tests (or parameters) that let you group, filter, or modify how tests run. They are created using `pytest.mark.<name>`. They are useful for:
* Select tests to run `pytest -m mysql`.
* Skip or xfail under conditions.
* Categorise tests (e.g. slow, integration, network).

Combine fixtures with marks for conditional testing:
```python
@pytest.fixture(params=[
    pytest.param("mysql", marks=pytest.mark.mysql),
    pytest.param("postgresql", marks=pytest.mark.postgres),
])
def database_type(request):
    """Parameterized fixture with conditional marks."""
    return request.param
```
This means:
    * You can now run only the MySQL-related tests: `pytest -m mysql`
    * Or only PostgreSQL-related tests: `pytest -m postgres`

**Marks** are pytest’s way of tagging tests or parameters so you can control their behavior (selection, skipping, grouping, etc.).

#### 4.4 Best practices
1. Keep Fixtures Focused: Each fixture should have a single, clear responsability.
2. Use Appropriate Scopes: Choose the narrowest scope that works to avoid side effects:
    * Use `function` scope for isolation.
    * Use broader scopes (`module`, `session`) for expensive operations.
3. Name Fixtures Clearly: Use descriptive names that indicate what the fixture provides. 
4. Place Common Fixtures in `conftest.py`:
    ```python
    # conftest.py
    import pytest

    @pytest.fixture(scope="session")
    def api_client():
        """Shared API client for all tests."""
        client = APIClient(base_url="https://api.example.com")
        yield client
        client.close()
    ```
5. Document Your Fixtures: Include docstrings explaining what each fixture does and what it returns.

#### 4.5 Common Fixture Patterns
##### 4.5.1 Database Testing
```python
@pytest.fixture(scope="session")
def db_engine():
    """Create a database engine for the test session."""
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    yield engine
    Base.metadata.drop_all(engine)

@pytest.fixture
def db_session(db_engine):
    """Create a new database session for each test."""
    Session = sessionmaker(bind=db_engine)
    session = Session()
    yield session
    session.rollback()
    session.close()
```
##### 4.5.2 API Testing
```python
@pytest.fixture
def mock_api_response():
    """Mock API response data."""
    return {
        "status": "success",
        "data": {"id": 1, "name": "Test User"}
    }

@pytest.fixture
def api_client(mock_api_response, monkeypatch):
    """Create a mocked API client."""
    def mock_get(*args,* *kwargs):
        return mock_api_response
    
    monkeypatch.setattr("requests.get", mock_get)
    return APIClient()
```
##### 4.5.3 File Testing
```python
@pytest.fixture
def sample_csv_file(tmp_path):
    """Create a sample CSV file in a temporary directory."""
    csv_file = tmp_path / "sample.csv"
    csv_file.write_text("id,name,value\n1,Alice,100\n2,Bob,200")
    return csv_file

def test_csv_import(sample_csv_file):
    """Test CSV import with a temporary file."""
    df = pd.read_csv(sample_csv_file)
    assert len(df) == 2
    assert "name" in df.columns
```

#### 4.6 Debugging Fixtures
To see all available fixtures in your test suite: `pytest --fixtures`

To see the order in which fixtures are called: `pytest --setup-show test_file.py`

#### 4.7 PyTest Namespace
In some cases, you may want to test a series of functions dependent on each other, meaning the return of one function is used as an argument to the other function.

In such cases, you can store your test cases' results either in the Pytest Namespace or Cache.
##### 4.7.1 Method 1: Using Namespace
The `conftest.py` file serves as a means of providing fixtures for an entire directory. Any test can use fixtures defined in a conftest.py in that package.

* The example below uses the Namespace to store and access the Dataframe object.
    ```python
    # conftest.py
    import pytest
    def df_plugin():
        return None
    # Creating a Dataframe object 'pytest.df' in Namespace
    def pytest_configure():
        pytest.df = df_plugin()
    ```
* Once you have the `conftest.py` above ready, you can access and redefine `pytest.df` in test functions as:
    ```python
    # Test function
    # See the `pytest.df = df` statement to store the variable in Namespace
    def test_import_data():
        try:
            df = import_data("./data/bank_data.csv")
        except FileNotFoundError as err:
            logging.error("File not found")
            raise err
        '''
        Some assertion statements per your requirement.
        '''
        pytest.df = df
        return df
    ```
* Next, you can access the Dataframe object in the `test_function_two()` as:
    ```python
    # Test function
    # See the `df = pytest.df` statement accessing the Dataframe object from Namespace
    def test_function_two():
        df = pytest.df
        '''
        Some assertion statements per your requirement.
        '''
    ```

**Option 1:**
```md
tests
├── test_group_1.py
├── test_group_2.py
└── test_group_3.py
```
```bash
pytest tests/ -vv
```
`-vv` makes run all the tests

**Option 2:**
```md
tests
├── conftest.py
├── test_group_1.py
├── test_group_2.py
└── test_group_3.py
```
`conftest.py`: In this file we can add a special function called `pytest_addoption` and use a special fixture made available by `pytest`, called `parser`, like this:
```python
import pytest
import pandas as pd

def pytest_addoption(parser):
    parser.addoption("--input_artifact", action="store")


@pytest.fixture(scope="session")
def data(request):

    input_artifact = request.config.option.input_artifact

    if input_artifact is None:
        pytest.fail("--input_artifact missing on command line")

    local_path = run.use_artifact(input_artifact).file()
    return pd.read_csv(local_path)
```
The `.addoption` method of the `parser` object adds an option that is going to be available on the command line. By having this code in `conftest.py` we can now run pytest as:
```bash
pytest tests/ -vv --input_artifact example/my_artifact:latest
```
##### 4.7.2 Method 2: Using Cache
Cache helps in saving time on repeated test runs, as well as sharing data between tests.
* The cache object is available via `request.config.cache.set()` or `request.config.cache.get()` fixture as:
    ```python
    # Test function 
    # It uses the built-in request fixture
    def test_import_data(request):
        try:
            df = import_data("./data/bank_data.csv")
        except FileNotFoundError as err:
            logging.error("File not found")
            raise err
        '''
        Some assertion statements per your requirement.
        '''
    
        request.config.cache.set('cache_df', df)
        return df
    ```
* You can access the Dataframe object in the `test_function_two()` as:
    ```python
    # Test function
    def test_function_two(request):
        df = request.config.cache.get('cache_df', None)
        '''
        Some assertion statements per your requirement.
        '''
    ```

#### 4.7 Resources
* [How to use fixture](https://docs.pytest.org/en/7.1.x/how-to/fixtures.html#fixture-parametrize)
* [Mocking External APIs in Python](https://realpython.com/python-mock-library/)
* [PyTest built in features](https://docs.pytest.org/en/stable/reference/fixtures.html#built-in-fixtures)
* [Conftest Documenation](https://docs.pytest.org/en/6.2.x/fixture.html#conftest-py-sharing-fixtures-across-multiple-files)
* [Config Cache Documentation](https://docs.pytest.org/en/6.2.x/cache.html#the-new-config-cache-object)
* [LinkedIn Post](https://www.linkedin.com/pulse/data-science-test-driven-development-sam-savage/)
* [Medium Post](https://medium.com/uk-hydrographic-office/test-driven-development-is-essential-for-good-data-science-heres-why-db7975a03a44)
* [Python Doc](https://docs.python-guide.org/writing/tests/)

#### 4.8 Summary
By mastering fixtures, you can:
* Write cleaner, more maintainable tests
* Reduce code duplication
* Create modular and reusable test components
* Implement sophisticated test scenarios with ease

Start with simple fixtures and gradually incorporate advanced patterns as your testing needs grow.


## 5. Logging
Logging is the process of recording messages to describe events that have occurred while running your software. Logging is valuable for understanding the events that occur while running your program.

Tips:
* Be professional and clear.
    ```
    🔴 Bad: Hmmm... this isn't working???
    🔴 Bad: idk.... :(
    🟢 Good: Couldn't parse file.
    ```
* Be concise and use normal capitalization.
    ```
    🔴 Bad: Start Product Recommendation Process
    🔴 Bad: We have completed the steps necessary and will now proceed with the recommendation process for the records in our product database.
    🟢 Good: Generating product recommendations.
    ```
* Choose the appropriate level of capitalization.
    - `Debug`: Use this level for anything that happens in the program.
    - `Error`: Use this level to record any error that occurs.
    - `Info`: Use this level to record all actions that are user driven or system specific, such as regularly scheduled operations.
    - `Warning`: Use this level to record events that are unexpected or indicate a potential problem, but do not prevent the program from continuing to run. These may require attention or investigation but are not immediately harmful.
    - `Critical`: Use this level to record severe issues that cause the program to fail or prevent it from continuing safely. These events require immediate attention, as they represent unrecoverable errors or system-wide failures.
* Provide any useful information
    ```
    🔴 Bad: Failed to read location data
    🟢 Good: Failed to read location data: store_id 8324971
    ``` 

Template to set up logging.
```python
import logging

logging.basicConfig(
    filename='./results.log',
    level=logging.INFO,
    filemode='w',
    format='%(name)s - %(levelname)s - %(message)s')
``` 

We also saw three common levels to be logged. These three levels are:
1. `info`
2. `warning`
3. `error`
4. `debug`
5. `critical`

Logging in Python is a crucial tool for understanding and troubleshooting the behavior of your applications. It allows you to record relevant information, such as error messages, warnings, and informational messages, to various outputs such as the console, files, or even external services.


## 6. Parsing
It can be used to parse command line arguments that are passed to our scripts.

```python
import argparse

parser = argparse.ArgumentParser(description="This is a brief description of this script")

parser.add_argument("--number_1", type=float, help="First number", required=True)

parser.add_argument("--number_2", type=int, help="Second number", required=False, default=3)

```
We can define as many parameters as we need, and they all will become command line parameters of our script.
```console
python my_script.py --number_1 1.2 --number_2 3
```

Resources:
[Argparse Documentation](https://docs.python.org/3/library/argparse.html#the-add-argument-method)