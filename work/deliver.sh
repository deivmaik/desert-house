set -eu
ffmpeg -loglevel error -y -i "$1" -vf scale=2400:1500:flags=lanczos -frames:v 1 -update 1 "../outputs/Desert House - Outside.png"
ffmpeg -loglevel error -y -i "$2" -vf scale=2400:1500:flags=lanczos -frames:v 1 -update 1 "../outputs/Desert House - Midday.png"
