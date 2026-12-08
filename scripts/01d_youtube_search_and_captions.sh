#!/usr/bin/env bash
# YouTube search ran through Monid (litescrape /youtube/search, one call per country/language pair: see the list in docs/method.md).
# Captions were then pulled with yt-dlp, original language only, gently paced to avoid YouTube rate limits.
# A logged-in cookies file is needed from cloud machines. Point YT_COOKIES at yours; never commit it.
yt-dlp --cookies "$YT_COOKIES" --js-runtimes node --skip-download --write-auto-subs --write-subs \
  --sub-langs ".*-orig" --sub-format vtt --sleep-requests 1 --sleep-subtitles 2 --ignore-errors --no-overwrites \
  -o "subs/%(id)s.%(ext)s" -a urls.txt
