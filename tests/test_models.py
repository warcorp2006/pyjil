from pyjil.models import Person, person_greeting


def test_person_model_and_greeting():
    p = Person(name="Bob", age=30)
    assert p.name == "Bob"
    assert p.age == 30
    assert person_greeting(p) == "Hello, Bob!"
