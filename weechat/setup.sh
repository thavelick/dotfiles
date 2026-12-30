#!/bin/bash
set -e

if pgrep -x weechat >/dev/null; then
  echo "Quit WeeChat first; it overwrites its config files on exit." >&2
  exit 1
fi

# Populate ~/.config/weechat/sec.conf (Libera, Undernet and PIA proxy logins) from KeePassXC database
"$DOTFILES_HOME/bin/update-secrets" weechat

# The Twitch password is set later by `twitch-token`, since the token expires.
# ${raw:...} keeps WeeChat from expanding the secure data ref at setup time;
# it is expanded on connect instead.
# Undernet has no TLS. Its password field logs in to X while connecting: +x hides
# the hostname, -! still connects if X is down. https://www.undernet.org/loc/
# The PIA proxy hides the IP without that login. The nick, username and realname
# come from KeePassXC so that this public repo doesn't reveal them.
# shellcheck disable=SC2016  # WeeChat ${raw:...} syntax, not shell expansion
weechat-headless --no-connect \
  -r '/set irc.server_default.nicks "Natris1979"' \
  -r '/set irc.server_default.username "natris"' \
  -r '/set irc.server_default.realname "Natris"' \
  -r '/server add libera irc.libera.chat/6697 -tls' \
  -r '/set irc.server.libera.sasl_username "Natris1979"' \
  -r '/set irc.server.libera.sasl_password "${raw:${sec.data.libera}}"' \
  -r '/proxy addreplace pia socks5 proxy-nl.privateinternetaccess.com 1080 ${raw:${sec.data.pia_socks_username}} ${raw:${sec.data.pia_socks_password}}' \
  -r '/server add undernet us.undernet.org/6667 -notls' \
  -r '/set irc.server.undernet.proxy "pia"' \
  -r '/set irc.server.undernet.nicks "${raw:${sec.data.undernet_username}}"' \
  -r '/set irc.server.undernet.username "${raw:${sec.data.undernet_username}}"' \
  -r '/set irc.server.undernet.realname "${raw:${sec.data.undernet_username}}"' \
  -r '/set irc.server.undernet.password "-!+x ${raw:${sec.data.undernet_username}} ${raw:${sec.data.undernet_password}}"' \
  -r '/server add twitch irc.chat.twitch.tv/6697 -tls' \
  -r '/set irc.server.twitch.nicks "natris1979"' \
  -r '/set irc.server.twitch.username "natris1979"' \
  -r '/set irc.server.twitch.realname "natris1979"' \
  -r '/set irc.server.twitch.capabilities "*,twitch.tv/tags,twitch.tv/commands,twitch.tv/membership"' \
  -r '/filter add twitch_joinquit irc.twitch.* irc_join,irc_part,irc_quit *' \
  -r '/quit'
