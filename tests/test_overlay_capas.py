"""Regresiones estructurales del fallo de capas R1.3. No simula kernel OverlayFS."""
from pathlib import Path
import unittest
SCRIPT=(Path(__file__).resolve().parents[1]/'scripts/remasterizar_en_ubuntu.sh').read_text()
class TestMergeSquashFS(unittest.TestCase):
 def test_no_direct_unsquashfs_overlay(self):
  self.assertNotIn('unsquashfs -f -d "$ROOTFS"',SCRIPT)
  self.assertIn('unsquashfs -d "$layerdir" "$archive"',SCRIPT)
  self.assertNotIn('mkdir -p "$layerdir"',SCRIPT)
 def test_kernel_overlay_merges_in_reverse_priority(self):
  self.assertIn('for ((i=${#LAYER_DIRS[@]}-1;i>=0;i--))',SCRIPT)
  self.assertIn('mount -t overlay overlay -o "lowerdir=$LOWERS" "$MERGED"',SCRIPT)
 def test_preserves_xattrs_and_hardlinks(self):
  self.assertIn('rsync -aHAX --numeric-ids "$MERGED/" "$ROOTFS/"',SCRIPT)
 def test_early_probe(self):
  self.assertLess(SCRIPT.index('STAGE=preflight_overlayfs'),SCRIPT.index('STAGE=lectura_estructura_iso'))
  self.assertIn('[[ ! -L "$PROBE/merged/dracut/fips" ]]',SCRIPT)
 def test_cleanup_mount(self):
  self.assertIn('MOUNTS+=("$MERGED")',SCRIPT)
  self.assertIn('umount "$MERGED"',SCRIPT)
 def test_original_boot_replay(self):
  self.assertIn('-boot_image any replay',SCRIPT)
if __name__=='__main__':unittest.main()
