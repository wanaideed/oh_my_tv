// Poster slideshow: two <img> elements cross-fade. The next image is loaded
// in the hidden one first, so a slide only changes once it is ready.
(function () {
  var imgs = document.querySelectorAll("#slides img");
  var front = 0;
  var current = 0;

  imgs[0].src = POSTERS[0];
  imgs[0].className = "show";
  if (POSTERS.length < 2) return;

  setInterval(function () {
    var next = (current + 1) % POSTERS.length;
    var back = imgs[1 - front];
    back.onload = function () {
      back.className = "show";
      imgs[front].className = "";
      front = 1 - front;
      current = next;
    };
    back.src = POSTERS[next];
  }, SLIDE_SECONDS * 1000);
})();
