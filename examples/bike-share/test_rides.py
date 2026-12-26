from rides import average_minutes, read_rides


def test_average():
    rides = [{"minutes": 10.0}, {"minutes": 20.0}]
    assert average_minutes(rides) == 15.0


def test_read_rides():
    rides = read_rides("data/rides.csv")
    assert rides[0] == {"station": "Library", "minutes": 12.0}
