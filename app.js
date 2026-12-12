(function () {
  "use strict";

  var KIND_LABEL = { web: "늘 열림", homepc: "집 PC", artifact: "아티팩트" };
  // 남도 볼 수 있나: 인터넷 주소(web)면 누구나, 집 PC·아티팩트(기본 비공개)는 나만. 예외는 apps.json에 "public": true/false
  var SEE = { pub: "🌐 공개", me: "🔒 나만 보기" };
  function see(a) { return (typeof a.public === "boolean" ? a.public : a.kind === "web") ? "pub" : "me"; }
  var KIND_HINT = {
    web: "주소 알면 누구나",
    homepc: "내 기기에서만 (PC 켜져 있을 때)",
    artifact: "claude.ai 로그인 필요"
  };

  var state = { q: "" };
  var apps = [];

  var $ = function (id) { return document.getElementById(id); };
  // 폰에 옛 index.html이 남아 있으면(캐시) 목록 칸이 없음 → 새 주소로 한 번 다시 열어 새 화면을 받음
  if (!$("list")) {
    if (!/[?&]v=/.test(location.search)) location.replace(location.pathname + "?v=" + Date.now());
    return;
  }

  function el(tag, attrs, children) {
    var n = document.createElement(tag);
    Object.keys(attrs || {}).forEach(function (k) {
      if (k === "text") n.textContent = attrs[k];
      else n.setAttribute(k, attrs[k]);
    });
    (children || []).forEach(function (c) { if (c) n.appendChild(c); });
    return n;
  }

  // 공유: 폰은 공유 창, 안 되는 브라우저는 주소 복사
  function shareBtn(a) {
    var b = el("button", { "class": "add", type: "button", text: "공유", "aria-label": a.name + " 공유" });
    function say(t) { b.textContent = t; setTimeout(function () { b.textContent = "공유"; }, 1800); }
    b.addEventListener("click", function () {
      if (navigator.share) { navigator.share({ title: a.name, url: a.url }).catch(function () {}); return; }
      if (!navigator.clipboard) { prompt("이 주소를 복사하세요", a.url); return; }
      navigator.clipboard.writeText(a.url).then(function () { say("복사됨"); }, function () { prompt("이 주소를 복사하세요", a.url); });
    });
    return b;
  }

  function card(a, archived) {
    var link = el("a", { href: a.url, target: "_blank", rel: "noopener", text: a.name });
    var meta = el("div", { "class": "meta" }, [
      el("span", { "class": "badge " + see(a), text: SEE[see(a)] }),
      archived ? el("span", { "class": "reason", text: a.archive_reason || "" })
        : (KIND_HINT[a.kind] ? el("span", { "class": "hint", text: KIND_HINT[a.kind] }) : null)
    ]);
    var body = el("div", { "class": "body" }, [
      el("p", { "class": "name" }, [link]),
      el("p", { "class": "desc", text: a.desc }),
      meta
    ]);
    var icon = el("img", { src: "icons/" + a.id + "-180.png", alt: "", width: "52", height: "52", loading: "lazy" });
    var add = archived ? null : el("a", {
      "class": "add",
      href: "a/" + a.id + "/",
      target: "_blank",
      text: "홈화면에 추가",
      "aria-label": a.name + " 홈화면에 추가"
    });
    var acts = archived ? null : el("div", { "class": "acts" }, [see(a) === "pub" ? shareBtn(a) : null, add]);
    return el("li", { "class": "card " + see(a) }, [icon, body, acts]);
  }

  function matches(a) {
    if (!state.q) return true;
    var hay = (a.name + " " + a.desc + " " + a.project + " " + (KIND_LABEL[a.kind] || "") + " " + SEE[see(a)]).toLowerCase();
    return hay.indexOf(state.q) !== -1;
  }

  function render() {
    var active = apps.filter(function (a) { return a.status === "active"; });
    var archived = apps.filter(function (a) { return a.status !== "active"; });

    $("count").innerHTML = "";
    $("count").append(String(active.length), el("small", { text: "개" }));

    ["pub", "me"].forEach(function (k) {
      $("n-" + k).textContent = active.filter(function (a) { return see(a) === k; }).length + "개";
    });

    // 공개·나만 나누지 않고 최신순 한 줄 (카드마다 꼬리표로 구분)
    var shown = active.filter(matches), list = $("list");
    list.replaceChildren.apply(list, shown.map(function (a) { return card(a, false); }));
    $("empty").hidden = shown.length > 0;

    var shownArc = archived.filter(matches);
    var alist = $("archive-list");
    alist.replaceChildren.apply(alist, shownArc.map(function (a) { return card(a, true); }));
    $("archive-title").textContent = "보관함 " + shownArc.length + "개";
    $("archive").hidden = shownArc.length === 0;
  }

  $("q").addEventListener("input", function (e) {
    state.q = e.target.value.trim().toLowerCase();
    render();
  });

  fetch("apps.json", { cache: "no-cache" })
    .then(function (r) {
      if (!r.ok) throw new Error("apps.json " + r.status);
      return r.json();
    })
    .then(function (data) { apps = data.apps || [];
      // 최신 것이 위로 (같은 때 넣은 것은 apps.json 순서대로)
      apps.sort(function (a, b) { return (b.added || "").localeCompare(a.added || ""); });
      render(); })
    .catch(function (err) {
      $("empty").hidden = false;
      $("empty").textContent = "목록을 못 불러왔어요 (" + err.message + ")";
    });
})();
