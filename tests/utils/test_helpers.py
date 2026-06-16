from ulink.utils.helpers import get_temporal_path_and_folder, launch_and_join_producer_and_consumer_threads


def test_get_temporal_path_and_folder():
    folder, path = get_temporal_path_and_folder("pre", "csv")
    assert folder in path
    assert path.endswith(".csv")


def test_launch_threads_joins():
    done = []

    def p():
        done.append("p")

    def c():
        done.append("c")

    launch_and_join_producer_and_consumer_threads(p, c, (), ())
    assert "p" in done and "c" in done

    launch_and_join_producer_and_consumer_threads(p, None, (), ())
    assert done.count("p") >= 2
