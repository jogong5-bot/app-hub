(function () {
  "use strict";

  var KIND_LABEL = { web: "늘 열림", homepc: "집 PC", artifact: "아티팩트" };
  var KIND_HINT = {
    web: "",
    homepc: "PC·Tailscale 켜져 있을 때",
    artifact: "claude.ai 로그인 필요"
  };

  var state = { kind: "all", q: "" };
  var apps = [];

  var $ = function (id) { return document.getElementById(id); };

  function el(tag, attrs, children) {
    var n = document.createElement(tag);
    Object.keys(attrs || {}).forEach(function (k) {
      if (k === "text") n.textContent = attrs[k];
      else n.setAttribute(k, attrs[k]);
    });
    (children || []).forEach(function (c) { if (c) n.appendChild(c); });
    return n;
  }

  function card(a, archived) {
    var link = el("a", { href: a.url, target: "_blank", rel: "noopener", text: a.name });
    var meta = el("div", { "class": "meta" }, [
      el("span", { "class": "badge", text: KIND_LABEL[a.kind] || a.kind }),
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
    return el("li", { "class": "card" }, [icon, body, add]);
  }

  function matches(a) {
    if (state.kind !== "all" && a.kind !== state.kind) return false;
    if (!state.q) return true;
    var hay = (a.name + " " + a.desc + " " + a.project + " " + (KIND_LABEL[a.kind] || "")).toLowerCase();
    return hay.indexOf(state.q) !== -1;
  }

  function render() {
    var active = apps.filter(function (a) { return a.status === "active"; });
    var archived = apps.filter(function (a) { return a.status !== "active"; });

    $("count").innerHTML = "";
    $("count").append(String(active.length), el("small", { text: "개" }));

    document.querySelectorAll(".chip").forEach(function (b) {
      var k = b.dataset.kind;
      var n = active.filter(function (a) { return k === "all" || a.kind === k; }).length;
      b.querySelector("span").textContent = n;
      b.setAttribute("aria-pressed", String(k === state.kind));
    });

    var shown = active.filter(matches);
    var list = $("list");
    list.replaceChildren.apply(list, shown.map(function (a) { return card(a, false); }));
    $("empty").hidden = shown.length > 0;

    var shownArc = archived.filter(matches);
    var alist = $("archive-list");
    alist.replaceChildren.apply(alist, shownArc.map(function (a) { return card(a, true); }));
    $("archive-title").textContent = "보관함 " + shownArc.length + "개";
    $("archive").hidden = shownArc.length === 0;
  }

  document.querySelectorAll(".chip").forEach(function (b) {
    b.addEventListener("click", function () { state.kind = b.dataset.kind; render(); });
  });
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
