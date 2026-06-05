from urllib.robotparser import RobotFileParser

def get_robot_parser(base_url):

    robots_url = base_url.rstrip("/") + "/robots.txt"

    rp = RobotFileParser()

    try:
        rp.set_url(robots_url)
        rp.read()
        return rp
    except:
        return None