# For apps that ship only ARM libraries: unpack them so they load on the x86_64 emulator.
for p in $(pm list packages -3 | cut -d: -f2); do
  apk=$(pm path $p | head -n 1 | cut -d: -f2)
  d=$(dirname $apk)
  unzip -l $apk 'lib/arm64-v8a/*' 2>/dev/null | grep -q '\.so$' || continue
  unzip -l $apk 'lib/x86_64/*' 2>/dev/null | grep -q '\.so$' && continue
  [ -n "$(ls $d/lib/arm64 2>/dev/null)" ] && continue
  mkdir -p $d/lib/arm64
  unzip -q -o -j $apk 'lib/arm64-v8a/*' -d $d/lib/arm64
  chown system:system $d/lib/arm64/*
  chmod 755 $d/lib/arm64/*
  restorecon -R $d/lib
  am force-stop $p
  echo "fixed $p"
done
