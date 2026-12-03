<?php
function cs_bones_svg(string $color): string {
  $bone = function (float $x, float $y, float $deg, float $s, float $op) use ($color): string {
    // a dog bone 64 units long: a rounded bar with two knobs at each end
    return '<g transform="translate(' . $x . ' ' . $y . ') rotate(' . $deg . ') scale(' . $s . ')" fill="' . $color . '" opacity="' . $op . '">'
      . '<rect x="-24" y="-5.5" width="48" height="11" rx="5.5"/><circle cx="-25" cy="-7" r="7.5"/><circle cx="-25" cy="7" r="7.5"/>'
      . '<circle cx="25" cy="-7" r="7.5"/><circle cx="25" cy="7" r="7.5"/></g>';
  };
  $svg = '<svg xmlns="http://www.w3.org/2000/svg" width="240" height="240" viewBox="0 0 240 240">'
    . $bone(52, 48, -32, 1, .13) . $bone(178, 64, 28, .7, .09) . $bone(120, 136, 8, .85, .11)
    . $bone(36, 186, 56, .6, .08) . $bone(196, 196, -48, 1, .12) . $bone(-4, 108, 72, .55, .07) . $bone(236, 108, 72, .55, .07) . '</svg>';
  return "url('data:image/svg+xml," . rawurlencode($svg) . "')";
}
function cs_yarn_svg(string $color, string $bg): string {
  $g = fn(float $x, float $y, float $deg, float $s, float $op, string $in) => '<g transform="translate(' . $x . ' ' . $y . ') rotate(' . $deg . ') scale(' . $s . ')" opacity="' . $op . '">' . $in . '</g>';
  $yarn = '<path d="M14 12c14 10 2 22 18 30s20-8 34 2" fill="none" stroke="' . $color . '" stroke-width="2.5" stroke-linecap="round"/><circle r="17" fill="' . $color . '"/>'
    . '<path d="M-15-6c8 4 22 4 30-2M-16 3c9 5 23 5 32-1M-12 11c7 3 17 3 24-1M-6-16c-5 10-5 22 0 32M4-17c6 9 7 23 2 33" fill="none" stroke="' . $bg . '" stroke-width="2"/>';
  $mouse = '<path d="M-16 4c0-12 14-18 26-12 6 3 9 8 9 12z" fill="' . $color . '"/><circle cx="2" cy="-9" r="5" fill="' . $color . '"/><circle cx="12" cy="-1" r="1.6" fill="' . $bg . '"/>'
    . '<path d="M-16 3c-10 0-12 10-22 6" fill="none" stroke="' . $color . '" stroke-width="2.2" stroke-linecap="round"/>';
  $wand = '<path d="M-34 22L14-6" stroke="' . $color . '" stroke-width="2.6" stroke-linecap="round"/><path d="M14-6c8-12 22-14 26-10-4 6-14 12-26 10z" fill="' . $color . '"/>'
    . '<path d="M14-6c4-14 16-22 22-20-2 8-10 16-22 20z" fill="' . $color . '"/><path d="M14-6l20-8" stroke="' . $bg . '" stroke-width="1.2"/>';
  $bell = '<circle r="9" fill="' . $color . '"/><circle cy="-11" r="3" fill="none" stroke="' . $color . '" stroke-width="2"/><path d="M-6 2h12M0 2v6" stroke="' . $bg . '" stroke-width="1.8" stroke-linecap="round"/>';
  $svg = '<svg xmlns="http://www.w3.org/2000/svg" width="240" height="240" viewBox="0 0 240 240">'
    . $g(46, 44, -10, 1, .14, $yarn) . $g(178, 58, 20, .9, .10, $mouse) . $g(118, 128, -18, .85, .11, $wand) . $g(204, 150, 0, .9, .12, $bell)
    . $g(42, 176, 30, .7, .09, $bell) . $g(150, 206, 8, .75, .10, $yarn) . $g(74, 110, -150, .7, .08, $mouse) . '</svg>';
  return "url('data:image/svg+xml," . rawurlencode($svg) . "')";
}
echo $argv[1]==="dog"? cs_bones_svg("#f2a93b") : cs_yarn_svg("#ff7eb6","#1c1030");