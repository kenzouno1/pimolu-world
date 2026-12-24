// Trang cũ chọn tiếng bằng dấu # (/privacy.html#vi). Link cũ như vậy được đưa tới đúng trang của tiếng đó.
(function () {
  var link = location.hash && document.querySelector('.doc-langs a[id="' + CSS.escape(decodeURIComponent(location.hash.slice(1))) + '"]')
  if (link && !link.hasAttribute('aria-current')) location.replace(link.href)
})()
