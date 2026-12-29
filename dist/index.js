const manifest = {"name":"Friend Activity"};
const API_VERSION = 3;
const internalAPIConnection = window.__DECKY_SECRET_INTERNALS_DO_NOT_USE_OR_YOU_WILL_BE_FIRED_deckyLoaderAPIInit;
if (!internalAPIConnection) {
    throw new Error('[@decky/api]: Failed to connect to the loader as as the loader API was not initialized. This is likely a bug in Decky Loader.');
}
let api;
try {
    api = internalAPIConnection.connect(API_VERSION, manifest.name);
}
catch {
    api = internalAPIConnection.connect(1, manifest.name);
    console.warn(`[@decky/api] Requested API version ${API_VERSION} but the running loader only supports version 1. Some features may not work.`);
}
if (api._version != API_VERSION) {
    console.warn(`[@decky/api] Requested API version ${API_VERSION} but the running loader only supports version ${api._version}. Some features may not work.`);
}
const callable = api.callable;
const addEventListener = api.addEventListener;
const removeEventListener = api.removeEventListener;
const tabsHook = api.tabsHook;
const definePlugin = (fn) => {
    return (...args) => {
        return fn(...args);
    };
};

var DefaultContext = {
  color: undefined,
  size: undefined,
  className: undefined,
  style: undefined,
  attr: undefined
};
var IconContext = SP_REACT.createContext && /*#__PURE__*/SP_REACT.createContext(DefaultContext);

var _excluded = ["attr", "size", "title"];
function _objectWithoutProperties(e, t) { if (null == e) return {}; var o, r, i = _objectWithoutPropertiesLoose(e, t); if (Object.getOwnPropertySymbols) { var n = Object.getOwnPropertySymbols(e); for (r = 0; r < n.length; r++) o = n[r], -1 === t.indexOf(o) && {}.propertyIsEnumerable.call(e, o) && (i[o] = e[o]); } return i; }
function _objectWithoutPropertiesLoose(r, e) { if (null == r) return {}; var t = {}; for (var n in r) if ({}.hasOwnProperty.call(r, n)) { if (-1 !== e.indexOf(n)) continue; t[n] = r[n]; } return t; }
function _extends() { return _extends = Object.assign ? Object.assign.bind() : function (n) { for (var e = 1; e < arguments.length; e++) { var t = arguments[e]; for (var r in t) ({}).hasOwnProperty.call(t, r) && (n[r] = t[r]); } return n; }, _extends.apply(null, arguments); }
function ownKeys(e, r) { var t = Object.keys(e); if (Object.getOwnPropertySymbols) { var o = Object.getOwnPropertySymbols(e); r && (o = o.filter(function (r) { return Object.getOwnPropertyDescriptor(e, r).enumerable; })), t.push.apply(t, o); } return t; }
function _objectSpread(e) { for (var r = 1; r < arguments.length; r++) { var t = null != arguments[r] ? arguments[r] : {}; r % 2 ? ownKeys(Object(t), true).forEach(function (r) { _defineProperty(e, r, t[r]); }) : Object.getOwnPropertyDescriptors ? Object.defineProperties(e, Object.getOwnPropertyDescriptors(t)) : ownKeys(Object(t)).forEach(function (r) { Object.defineProperty(e, r, Object.getOwnPropertyDescriptor(t, r)); }); } return e; }
function _defineProperty(e, r, t) { return (r = _toPropertyKey(r)) in e ? Object.defineProperty(e, r, { value: t, enumerable: true, configurable: true, writable: true }) : e[r] = t, e; }
function _toPropertyKey(t) { var i = _toPrimitive(t, "string"); return "symbol" == typeof i ? i : i + ""; }
function _toPrimitive(t, r) { if ("object" != typeof t || !t) return t; var e = t[Symbol.toPrimitive]; if (void 0 !== e) { var i = e.call(t, r); if ("object" != typeof i) return i; throw new TypeError("@@toPrimitive must return a primitive value."); } return ("string" === r ? String : Number)(t); }
function Tree2Element(tree) {
  return tree && tree.map((node, i) => /*#__PURE__*/SP_REACT.createElement(node.tag, _objectSpread({
    key: i
  }, node.attr), Tree2Element(node.child)));
}
function GenIcon(data) {
  return props => /*#__PURE__*/SP_REACT.createElement(IconBase, _extends({
    attr: _objectSpread({}, data.attr)
  }, props), Tree2Element(data.child));
}
function IconBase(props) {
  var elem = conf => {
    var attr = props.attr,
      size = props.size,
      title = props.title,
      svgProps = _objectWithoutProperties(props, _excluded);
    var computedSize = size || conf.size || "1em";
    var className;
    if (conf.className) className = conf.className;
    if (props.className) className = (className ? className + " " : "") + props.className;
    return /*#__PURE__*/SP_REACT.createElement("svg", _extends({
      stroke: "currentColor",
      fill: "currentColor",
      strokeWidth: "0"
    }, conf.attr, attr, svgProps, {
      className: className,
      style: _objectSpread(_objectSpread({
        color: props.color || conf.color
      }, conf.style), props.style),
      height: computedSize,
      width: computedSize,
      xmlns: "http://www.w3.org/2000/svg"
    }), title && /*#__PURE__*/SP_REACT.createElement("title", null, title), props.children);
  };
  return IconContext !== undefined ? /*#__PURE__*/SP_REACT.createElement(IconContext.Consumer, null, conf => elem(conf)) : elem(DefaultContext);
}

// THIS FILE IS AUTO GENERATED
function FaUsers (props) {
  return GenIcon({"attr":{"viewBox":"0 0 640 512"},"child":[{"tag":"path","attr":{"d":"M96 224c35.3 0 64-28.7 64-64s-28.7-64-64-64-64 28.7-64 64 28.7 64 64 64zm448 0c35.3 0 64-28.7 64-64s-28.7-64-64-64-64 28.7-64 64 28.7 64 64 64zm32 32h-64c-17.6 0-33.5 7.1-45.1 18.6 40.3 22.1 68.9 62 75.1 109.4h66c17.7 0 32-14.3 32-32v-32c0-35.3-28.7-64-64-64zm-256 0c61.9 0 112-50.1 112-112S381.9 32 320 32 208 82.1 208 144s50.1 112 112 112zm76.8 32h-8.3c-20.8 10-43.9 16-68.5 16s-47.6-6-68.5-16h-8.3C179.6 288 128 339.6 128 403.2V432c0 26.5 21.5 48 48 48h288c26.5 0 48-21.5 48-48v-28.8c0-63.6-51.6-115.2-115.2-115.2zm-223.7-13.4C161.5 263.1 145.6 256 128 256H64c-35.3 0-64 28.7-64 64v32c0 17.7 14.3 32 32 32h65.9c6.3-47.4 34.9-87.3 75.2-109.4z"},"child":[]}]})(props);
}function FaTrashAlt (props) {
  return GenIcon({"attr":{"viewBox":"0 0 448 512"},"child":[{"tag":"path","attr":{"d":"M32 464a48 48 0 0 0 48 48h288a48 48 0 0 0 48-48V128H32zm272-256a16 16 0 0 1 32 0v224a16 16 0 0 1-32 0zm-96 0a16 16 0 0 1 32 0v224a16 16 0 0 1-32 0zm-96 0a16 16 0 0 1 32 0v224a16 16 0 0 1-32 0zM432 32H312l-9.4-18.7A24 24 0 0 0 281.1 0H166.8a23.72 23.72 0 0 0-21.4 13.3L136 32H16A16 16 0 0 0 0 48v32a16 16 0 0 0 16 16h416a16 16 0 0 0 16-16V48a16 16 0 0 0-16-16z"},"child":[]}]})(props);
}function FaThumbsUp (props) {
  return GenIcon({"attr":{"viewBox":"0 0 512 512"},"child":[{"tag":"path","attr":{"d":"M104 224H24c-13.255 0-24 10.745-24 24v240c0 13.255 10.745 24 24 24h80c13.255 0 24-10.745 24-24V248c0-13.255-10.745-24-24-24zM64 472c-13.255 0-24-10.745-24-24s10.745-24 24-24 24 10.745 24 24-10.745 24-24 24zM384 81.452c0 42.416-25.97 66.208-33.277 94.548h101.723c33.397 0 59.397 27.746 59.553 58.098.084 17.938-7.546 37.249-19.439 49.197l-.11.11c9.836 23.337 8.237 56.037-9.308 79.469 8.681 25.895-.069 57.704-16.382 74.757 4.298 17.598 2.244 32.575-6.148 44.632C440.202 511.587 389.616 512 346.839 512l-2.845-.001c-48.287-.017-87.806-17.598-119.56-31.725-15.957-7.099-36.821-15.887-52.651-16.178-6.54-.12-11.783-5.457-11.783-11.998v-213.77c0-3.2 1.282-6.271 3.558-8.521 39.614-39.144 56.648-80.587 89.117-113.111 14.804-14.832 20.188-37.236 25.393-58.902C282.515 39.293 291.817 0 312 0c24 0 72 8 72 81.452z"},"child":[]}]})(props);
}function FaTag (props) {
  return GenIcon({"attr":{"viewBox":"0 0 512 512"},"child":[{"tag":"path","attr":{"d":"M0 252.118V48C0 21.49 21.49 0 48 0h204.118a48 48 0 0 1 33.941 14.059l211.882 211.882c18.745 18.745 18.745 49.137 0 67.882L293.823 497.941c-18.745 18.745-49.137 18.745-67.882 0L14.059 286.059A48 48 0 0 1 0 252.118zM112 64c-26.51 0-48 21.49-48 48s21.49 48 48 48 48-21.49 48-48-21.49-48-48-48z"},"child":[]}]})(props);
}function FaSyncAlt (props) {
  return GenIcon({"attr":{"viewBox":"0 0 512 512"},"child":[{"tag":"path","attr":{"d":"M370.72 133.28C339.458 104.008 298.888 87.962 255.848 88c-77.458.068-144.328 53.178-162.791 126.85-1.344 5.363-6.122 9.15-11.651 9.15H24.103c-7.498 0-13.194-6.807-11.807-14.176C33.933 94.924 134.813 8 256 8c66.448 0 126.791 26.136 171.315 68.685L463.03 40.97C478.149 25.851 504 36.559 504 57.941V192c0 13.255-10.745 24-24 24H345.941c-21.382 0-32.09-25.851-16.971-40.971l41.75-41.749zM32 296h134.059c21.382 0 32.09 25.851 16.971 40.971l-41.75 41.75c31.262 29.273 71.835 45.319 114.876 45.28 77.418-.07 144.315-53.144 162.787-126.849 1.344-5.363 6.122-9.15 11.651-9.15h57.304c7.498 0 13.194 6.807 11.807 14.176C478.067 417.076 377.187 504 256 504c-66.448 0-126.791-26.136-171.315-68.685L48.97 471.03C33.851 486.149 8 475.441 8 454.059V320c0-13.255 10.745-24 24-24z"},"child":[]}]})(props);
}function FaChevronUp (props) {
  return GenIcon({"attr":{"viewBox":"0 0 448 512"},"child":[{"tag":"path","attr":{"d":"M240.971 130.524l194.343 194.343c9.373 9.373 9.373 24.569 0 33.941l-22.667 22.667c-9.357 9.357-24.522 9.375-33.901.04L224 227.495 69.255 381.516c-9.379 9.335-24.544 9.317-33.901-.04l-22.667-22.667c-9.373-9.373-9.373-24.569 0-33.941L207.03 130.525c9.372-9.373 24.568-9.373 33.941-.001z"},"child":[]}]})(props);
}function FaChevronDown (props) {
  return GenIcon({"attr":{"viewBox":"0 0 448 512"},"child":[{"tag":"path","attr":{"d":"M207.029 381.476L12.686 187.132c-9.373-9.373-9.373-24.569 0-33.941l22.667-22.667c9.357-9.357 24.522-9.375 33.901-.04L224 284.505l154.745-154.021c9.379-9.335 24.544-9.317 33.901.04l22.667 22.667c9.373 9.373 9.373 24.569 0 33.941L240.971 381.476c-9.373 9.372-24.569 9.372-33.942 0z"},"child":[]}]})(props);
}function FaArrowLeft (props) {
  return GenIcon({"attr":{"viewBox":"0 0 448 512"},"child":[{"tag":"path","attr":{"d":"M257.5 445.1l-22.2 22.2c-9.4 9.4-24.6 9.4-33.9 0L7 273c-9.4-9.4-9.4-24.6 0-33.9L201.4 44.7c9.4-9.4 24.6-9.4 33.9 0l22.2 22.2c9.5 9.5 9.3 25-.4 34.3L136.6 216H424c13.3 0 24 10.7 24 24v32c0 13.3-10.7 24-24 24H136.6l120.5 114.8c9.8 9.3 10 24.8.4 34.3z"},"child":[]}]})(props);
}function FaRegComment (props) {
  return GenIcon({"attr":{"viewBox":"0 0 512 512"},"child":[{"tag":"path","attr":{"d":"M256 32C114.6 32 0 125.1 0 240c0 47.6 19.9 91.2 52.9 126.3C38 405.7 7 439.1 6.5 439.5c-6.6 7-8.4 17.2-4.6 26S14.4 480 24 480c61.5 0 110-25.7 139.1-46.3C192 442.8 223.2 448 256 448c141.4 0 256-93.1 256-208S397.4 32 256 32zm0 368c-26.7 0-53.1-4.1-78.4-12.1l-22.7-7.2-19.5 13.8c-14.3 10.1-33.9 21.4-57.5 29 7.3-12.1 14.4-25.7 19.9-40.2l10.6-28.1-20.6-21.8C69.7 314.1 48 282.2 48 240c0-88.2 93.3-160 208-160s208 71.8 208 160-93.3 160-208 160z"},"child":[]}]})(props);
}

// THIS FILE IS AUTO GENERATED
function BsGearFill (props) {
  return GenIcon({"attr":{"fill":"currentColor","viewBox":"0 0 16 16"},"child":[{"tag":"path","attr":{"d":"M9.405 1.05c-.413-1.4-2.397-1.4-2.81 0l-.1.34a1.464 1.464 0 0 1-2.105.872l-.31-.17c-1.283-.698-2.686.705-1.987 1.987l.169.311c.446.82.023 1.841-.872 2.105l-.34.1c-1.4.413-1.4 2.397 0 2.81l.34.1a1.464 1.464 0 0 1 .872 2.105l-.17.31c-.698 1.283.705 2.686 1.987 1.987l.311-.169a1.464 1.464 0 0 1 2.105.872l.1.34c.413 1.4 2.397 1.4 2.81 0l.1-.34a1.464 1.464 0 0 1 2.105-.872l.31.17c1.283.698 2.686-.705 1.987-1.987l-.169-.311a1.464 1.464 0 0 1 .872-2.105l.34-.1c1.4-.413 1.4-2.397 0-2.81l-.34-.1a1.464 1.464 0 0 1-.872-2.105l.17-.31c.698-1.283-.705-2.686-1.987-1.987l-.311.169a1.464 1.464 0 0 1-2.105-.872zM8 10.93a2.929 2.929 0 1 1 0-5.86 2.929 2.929 0 0 1 0 5.858z"},"child":[]}]})(props);
}

const PLUGIN_VERSION = "1.1.98";
const STR = {
    id: {
        daily: "Aktivitas harian", readMore: "Baca selengkapnya", close: "Tutup",
        rate: "Rate up", removeRate: "Hapus rate up",
        rateFailed: "Rate up gagal",
        voterOne: "1 orang lainnya menyukai ini",
        voterOneOwner: "1 orang lainnya menyukai ini, termasuk {owner}",
        voterMany: "{count} orang lainnya menyukai ini",
        reviewNone: "Belum ada yang menganggap ulasan ini membantu",
        reviewOne: "1 orang menganggap ulasan ini membantu",
        reviewMany: "{count} orang menganggap ulasan ini membantu",
        comments: "Komentar",
        hideComments: "Sembunyikan komentar", writeComment: "Tulis komentar",
        sendComment: "Kirim", loading: "Memuat feed...",
        loadOlder: "Lainnya", imageFailed: "Gambar tidak bisa dimuat", openImage: "Buka gambar", openStore: "Buka di Steam Store", openLink: "Buka link", openProfile: "Buka profil", loadingOlder: "Memuat aktivitas lama", noActivity: "Belum ada aktivitas teman yang tampil",
        postPlaceholder: "Post status ke teman...", tagGame: "Tag game", addTag: "Tambahkan tag game", selectedTag: "Tag game terpilih", noTag: "Tanpa tag",
        post: "Post", refresh: "Muat ulang feed", home: "Beranda", settings: "Pengaturan", back: "Kembali",
        searchGames: "Cari judul game di Steam", searching: "Mencari di katalog Steam...",
        noSearchResults: "Game tidak ditemukan",
        language: "Bahasa", systemLanguage: "Bahasa Sistem", qamTab: "Tab di QAM",
        qamTabDesc: "Tampilkan tab sendiri di Quick Access Menu Steam",
        qamPosition: "Urutan tab di QAM", posFirst: "Pertama", posSecond: "Kedua",
        posThird: "Ketiga", posLast: "Terakhir",
        moveUp: "Naikkan Friend Activity", moveDown: "Turunkan Friend Activity",
        toTop: "Ke atas", toBottom: "Ke bawah",
        tabNotifications: "Notifikasi", tabRemotePlay: "Remote Play",
        tabVoiceChat: "Obrolan suara", tabFriends: "Teman",
        tabQuickSettings: "Pengaturan cepat", tabPerformance: "Performa",
        tabHelp: "Bantuan", tabSoundtracks: "Soundtrack", tabPlugin: "Plugin",
        posNote: "Posisi di antara tab plugin QAM, sesudah tab bawaan Steam. Tutup lalu buka lagi QAM supaya urutan baru terlihat.",
        feedLangNote: "Bahasa label plugin dan feed mengikuti pilihan ini.",
        sent: "terkirim", failed: "gagal terkirim", status: "Status", comment: "Komentar", statusPendingFeed: "Status belum tampil di Beranda",
        deleteStatus: "Hapus status", deleteStatusTitle: "Hapus status ini?", deleteStatusBody: "Status akan dihapus dari Steam dan tidak bisa dikembalikan.", deleteStatusFailed: "Status gagal dihapus",
        deleteComment: "Hapus komentar", deleteCommentTitle: "Hapus komentar ini?", deleteCommentBody: "Komentar akan dihapus dari Steam dan tidak bisa dikembalikan.", deleteCommentFailed: "Komentar gagal dihapus", justNow: "Baru saja",
    },
    en: {
        daily: "Daily activity", readMore: "Read more", close: "Close",
        rate: "Rate up", removeRate: "Remove rate up",
        rateFailed: "Rate up failed",
        voterOne: "1 person rated this up",
        voterOneOwner: "1 person rated this up, including {owner}",
        voterMany: "{count} people rated this up",
        reviewNone: "No one has rated this review as helpful",
        reviewOne: "1 person found this review helpful",
        reviewMany: "{count} people found this review helpful",
        comments: "Comments",
        hideComments: "Hide comments", writeComment: "Write a comment",
        sendComment: "Send", loading: "Loading feed...",
        loadOlder: "More", imageFailed: "Image could not load", openImage: "Open image", openStore: "Open in Steam Store", openLink: "Open link", openProfile: "Open profile", loadingOlder: "Loading older activity", noActivity: "No friend activity to show yet",
        postPlaceholder: "Post a status to your friends...", tagGame: "Tag with game", addTag: "Add a game tag", selectedTag: "Selected game tag", noTag: "No tag",
        post: "Post", refresh: "Refresh feed", home: "Home", settings: "Settings", back: "Back",
        searchGames: "Search Steam game titles", searching: "Searching the Steam catalog...",
        noSearchResults: "No games found",
        language: "Language", systemLanguage: "System language", qamTab: "QAM Tab",
        qamTabDesc: "Show its own tab in the Steam Quick Access Menu",
        qamPosition: "Tab order in QAM", posFirst: "First", posSecond: "Second",
        posThird: "Third", posLast: "Last",
        moveUp: "Move Friend Activity up", moveDown: "Move Friend Activity down",
        toTop: "To the top", toBottom: "To the bottom",
        tabNotifications: "Notifications", tabRemotePlay: "Remote Play",
        tabVoiceChat: "Voice Chat", tabFriends: "Friends",
        tabQuickSettings: "Quick settings", tabPerformance: "Performance",
        tabHelp: "Help", tabSoundtracks: "Soundtracks", tabPlugin: "Plugin",
        posNote: "Position among QAM plugin tabs, after the built-in Steam tabs. Close and reopen QAM to see the new order.",
        feedLangNote: "Plugin labels and the feed follow this choice.",
        sent: "sent", failed: "failed to send", status: "Status", comment: "Comment", statusPendingFeed: "Status is not showing in Home yet",
        deleteStatus: "Delete status", deleteStatusTitle: "Delete this status?", deleteStatusBody: "The status will be deleted from Steam and cannot be restored.", deleteStatusFailed: "Status could not be deleted",
        deleteComment: "Delete comment", deleteCommentTitle: "Delete this comment?", deleteCommentBody: "The comment will be deleted from Steam and cannot be restored.", deleteCommentFailed: "Comment could not be deleted", justNow: "Just now",
    },
};
const getFeed = callable("get_feed");
const setAnalogScrollActive = callable("set_analog_scroll_active");
const getSettings = callable("get_settings");
const searchGames = callable("search_games");
const setSettings = callable("set_settings");
const QAM_TAB_ID = 20261229;
function browserLanguage() {
    const value = String((typeof navigator !== "undefined" && navigator.language) || "").toLowerCase();
    return value.startsWith("id") || value.startsWith("in") ? "id" : "en";
}
function resolvedLanguage(settings) {
    if (settings.resolvedLanguage === "id" || settings.resolvedLanguage === "en") {
        return settings.resolvedLanguage;
    }
    if (settings.language === "id" || settings.language === "en") {
        return settings.language;
    }
    return settings.systemLanguage === "id" || settings.systemLanguage === "en"
        ? settings.systemLanguage
        : browserLanguage();
}
function normalizeSettings(settings) {
    const language = settings.language === "id" || settings.language === "en"
        ? settings.language
        : "system";
    const system = settings.systemLanguage === "id" || settings.systemLanguage === "en"
        ? settings.systemLanguage
        : browserLanguage();
    return {
        ...settings,
        language,
        systemLanguage: system,
        resolvedLanguage: language === "system" ? system : language,
    };
}
let currentSettings = normalizeSettings({
    language: "system",
    resolvedLanguage: browserLanguage(),
    systemLanguage: browserLanguage(),
    qamTab: true,
    qamPosition: "last",
});
let currentTagSelection = null;
function publishTagSelection(app) {
    currentTagSelection = app;
    window.dispatchEvent(new CustomEvent("friend-activity-tag-selection", { detail: app }));
}
let qamColumnState = { tabs: [], ownIndex: -1 };
let qamOrderPatches = [];
let qamOrderPatchInstalled = false;
let ownQamEntry = null;
const qamTabArrays = new Set();
const qamPublishPending = new Set();
const qamInnerColumns = new WeakMap();
function isLegacyQamPosition(position) {
    return ["first", "second", "third", "last"].includes(position);
}
function qamPositionIndex(column, position, ownIndex = -1) {
    if (position === "top")
        return 0;
    if (position === "bottom")
        return column.length;
    if (position.startsWith("before:")) {
        const key = Number(position.slice("before:".length));
        const index = column.findIndex((tab) => tab.key === key);
        return index >= 0 ? index : column.length;
    }
    if (ownIndex >= 0)
        return Math.min(ownIndex, column.length);
    return column.length;
}
function qamPositionAt(column, index) {
    if (index <= 0)
        return "top";
    if (index >= column.length)
        return "bottom";
    return `before:${column[index].key}`;
}
function fallbackQamColumn() {
    const tabs = [
        { key: 5198407, title: "ORIGAMI" },
        { key: 0, title: null },
        { key: 3, title: null },
        { key: 4, title: null },
        { key: 5, title: null },
        { key: 7, title: null },
        { key: 6, title: null },
        { key: 999, title: "Decky" },
    ];
    try {
        const state = tabsHook.qamState;
        if (state && Array.isArray(state._tabs)) {
            state._tabs.forEach((tab) => {
                if (tab.id !== QAM_TAB_ID && !tabs.some((item) => item.key === tab.id)) {
                    tabs.push({ key: tab.id, title: null });
                }
            });
        }
    }
    catch (e) { }
    return tabs;
}
function publishQamColumn(tabs) {
    const ownIndex = tabs.findIndex((tab) => tab && tab.key === QAM_TAB_ID);
    const column = tabs
        .filter((tab) => tab && typeof tab.key === "number" && tab.key !== QAM_TAB_ID)
        .map((tab) => ({
        key: tab.key,
        title: typeof tab.title === "string" ? tab.title : null,
    }));
    const changed = ownIndex !== qamColumnState.ownIndex ||
        column.length !== qamColumnState.tabs.length ||
        column.some((tab, index) => tab.key !== qamColumnState.tabs[index]?.key);
    if (!changed)
        return;
    qamColumnState = { tabs: column, ownIndex };
    queueMicrotask(() => {
        window.dispatchEvent(new CustomEvent("friend-activity-qam-column", {
            detail: qamColumnState,
        }));
    });
}
function getOwnQamEntry(tabs) {
    const existing = Array.isArray(tabs)
        ? tabs.find((tab) => tab && tab.key === QAM_TAB_ID)
        : null;
    if (existing && existing !== ownQamEntry) {
        ownQamEntry = existing;
    }
    if (!ownQamEntry) {
        ownQamEntry = { key: QAM_TAB_ID };
    }
    ownQamEntry.title = SP_JSX.jsx(HeaderTitle, { variant: "qam" });
    ownQamEntry.tab = SP_JSX.jsx(FaUsers, {});
    ownQamEntry.panel = SP_JSX.jsx(Content, { qam: true }, PLUGIN_VERSION);
    ownQamEntry.__friendActivityVersion = PLUGIN_VERSION;
    return ownQamEntry;
}
function arrangeQamTabs(tabs) {
    if (!Array.isArray(tabs))
        return;
    qamTabArrays.add(tabs);
    const own = getOwnQamEntry(tabs);
    const kept = tabs.filter((tab) => tab &&
        typeof tab.key === "number" &&
        (tab.key !== QAM_TAB_ID || (currentSettings.qamTab && tab === own)));
    if (kept.length !== tabs.length) {
        tabs.splice(0, tabs.length, ...kept);
    }
    if (currentSettings.qamTab) {
        if (!tabs.includes(own))
            tabs.push(own);
        const from = tabs.indexOf(own);
        tabs.splice(from, 1);
        const column = tabs.map((tab) => ({ key: tab.key, title: null }));
        let index;
        if (isLegacyQamPosition(currentSettings.qamPosition)) {
            const deckyIndex = column.findIndex((tab) => tab.key === 999);
            const base = deckyIndex >= 0 ? deckyIndex : column.length;
            index =
                currentSettings.qamPosition === "first"
                    ? base
                    : currentSettings.qamPosition === "second"
                        ? Math.min(base + 1, column.length)
                        : currentSettings.qamPosition === "third"
                            ? Math.min(base + 2, column.length)
                            : column.length;
        }
        else {
            index = qamPositionIndex(column, currentSettings.qamPosition);
        }
        tabs.splice(index, 0, own);
    }
    if (!qamPublishPending.has(tabs)) {
        qamPublishPending.add(tabs);
        queueMicrotask(() => {
            qamPublishPending.delete(tabs);
            publishQamColumn(tabs);
        });
    }
}
function qamPropsOf(node) {
    if (!node || typeof node !== "object" || !("props" in node))
        return undefined;
    const props = node.props;
    return props && typeof props === "object" ? props : undefined;
}
function qamComponentSource(value) {
    if (!value || typeof value !== "object" || !("type" in value))
        return "";
    return typeof value.type === "function" ? value.type.toString() : "";
}
function FriendQamColumn(props) {
    const [, setPlacementTick] = SP_REACT.useState(0);
    SP_REACT.useEffect(() => {
        const onPlacement = () => setPlacementTick((value) => value + 1);
        window.addEventListener("friend-activity-qam-placement", onPlacement);
        return () => window.removeEventListener("friend-activity-qam-placement", onPlacement);
    }, []);
    const OriginalColumn = props.__friendActivityColumn;
    const { __friendActivityColumn, ...rest } = props;
    arrangeQamTabs(rest.tabs);
    return SP_JSX.jsx(OriginalColumn, { ...rest });
}
function friendInnerColumn(OriginalColumn) {
    let wrapped = qamInnerColumns.get(OriginalColumn);
    if (!wrapped) {
        wrapped = function FriendInnerColumn(props) {
            const [, setPlacementTick] = SP_REACT.useState(0);
            SP_REACT.useEffect(() => {
                const onPlacement = () => setPlacementTick((value) => value + 1);
                window.addEventListener("friend-activity-qam-placement", onPlacement);
                return () => window.removeEventListener("friend-activity-qam-placement", onPlacement);
            }, []);
            arrangeQamTabs(props.tabs);
            return SP_JSX.jsx(OriginalColumn, { ...props });
        };
        qamInnerColumns.set(OriginalColumn, wrapped);
    }
    return wrapped;
}
function installQamOrderPatch() {
    if (qamOrderPatchInstalled)
        return;
    try {
        if (typeof DFL === "undefined")
            return;
        const findInSteam = (test) => {
            const exported = DFL.findModuleExport?.(test);
            return exported ?? DFL.findVar?.(test);
        };
        const renderers = ["QuickAccessMenuBrowserView", "QuickAccessMenuEmbedded"]
            .map((name) => findInSteam((value) => qamComponentSource(value).includes(name)))
            .filter((renderer) => renderer && typeof renderer === "object");
        const uniqueRenderers = [...new Set(renderers)];
        if (!uniqueRenderers.length)
            return;
        const findMenu = (tree) => DFL.findInReactTree(tree, (node) => qamPropsOf(node)?.onFocusNavDeactivated !== undefined);
        const wrapColumn = DFL.createReactTreePatcher([findMenu], (_args, tree) => {
            const node = DFL.findInReactTree(tree, (candidate) => Array.isArray(qamPropsOf(candidate)?.tabs));
            if (node &&
                typeof node === "object" &&
                "type" in node &&
                node.type !== FriendQamColumn &&
                (typeof node.type === "function" ||
                    (node.type && typeof node.type === "object"))) {
                const origamiColumn = node.props?.origamiColumn;
                if (origamiColumn &&
                    origamiColumn.column &&
                    origamiColumn.column !== FriendQamColumn) {
                    node.props = {
                        ...node.props,
                        origamiColumn: {
                            ...origamiColumn,
                            column: friendInnerColumn(origamiColumn.column),
                        },
                    };
                }
                else {
                    node.props = {
                        ...node.props,
                        __friendActivityColumn: node.type,
                    };
                    node.type = FriendQamColumn;
                }
            }
            return tree;
        }, "Friend Activity tab order");
        qamOrderPatches = uniqueRenderers.map((renderer) => DFL.afterPatch(renderer, "type", wrapColumn));
        qamOrderPatchInstalled = true;
        const container = document.getElementById("root");
        if (container && DFL.getReactRoot && DFL.findInReactTree) {
            const mounted = DFL.findInReactTree(DFL.getReactRoot(container), (candidate) => uniqueRenderers.includes(candidate?.elementType));
            if (mounted && mounted.elementType) {
                mounted.type = mounted.elementType.type;
                if (mounted.alternate)
                    mounted.alternate.type = mounted.type;
            }
        }
    }
    catch (e) {
        qamOrderPatchInstalled = false;
        qamOrderPatches = [];
    }
}
function removeQamOrderPatch() {
    qamTabArrays.forEach((tabs) => {
        const kept = tabs.filter((tab) => tab?.key !== QAM_TAB_ID);
        if (kept.length !== tabs.length)
            tabs.splice(0, tabs.length, ...kept);
    });
    qamTabArrays.clear();
    qamOrderPatches.forEach((patch) => {
        try {
            patch?.unpatch?.();
        }
        catch (e) { }
    });
    qamOrderPatches = [];
    qamOrderPatchInstalled = false;
}
function refreshMountedQamEntries() {
    try {
        if (typeof DFL === "undefined" || !DFL.getReactRoot)
            return;
        const container = document.getElementById("root");
        if (!container)
            return;
        const arrays = new Set();
        const seen = new Set();
        const stack = [DFL.getReactRoot(container)];
        while (stack.length) {
            const node = stack.pop();
            if (!node || typeof node !== "object" || seen.has(node))
                continue;
            seen.add(node);
            if (node.child)
                stack.push(node.child);
            if (node.sibling)
                stack.push(node.sibling);
            const props = node.memoizedProps || node.props;
            if (props?.tab?.key === QAM_TAB_ID) {
                getOwnQamEntry([props.tab]);
                arrays.add([props.tab]);
            }
            const tabs = props?.tabs;
            if (Array.isArray(tabs)) {
                const keys = new Set(tabs.map((tab) => tab?.key).filter((key) => typeof key === "number"));
                if (keys.has(QAM_TAB_ID) ||
                    (keys.has(999) && keys.has(0) && keys.has(3) && keys.has(4))) {
                    arrays.add(tabs);
                }
            }
            const typeName = typeof node.type === "function" ? node.type.name : node.type?.name;
            if (typeName === "Content" &&
                node.type !== Content &&
                props?.qam === true &&
                node.key !== `stale-${PLUGIN_VERSION}`) {
                node.key = `stale-${PLUGIN_VERSION}`;
                if (node.alternate) {
                    node.alternate.key = `stale-${PLUGIN_VERSION}`;
                }
            }
            if (typeName === "FriendInnerColumn" && node.child?.type) {
                let original = node.child;
                while (original?.child?.type &&
                    (typeof original.type === "function"
                        ? original.type.name
                        : original.type?.name) === "FriendInnerColumn") {
                    original = original.child;
                }
                const nextType = friendInnerColumn(original.type);
                if (node.type !== nextType) {
                    node.type = nextType;
                    node.elementType = nextType;
                    if (node.alternate) {
                        node.alternate.type = nextType;
                        node.alternate.elementType = nextType;
                    }
                }
            }
            else if (typeName === "FriendQamColumn" &&
                node.type !== FriendQamColumn) {
                node.type = FriendQamColumn;
                node.elementType = FriendQamColumn;
                if (node.alternate) {
                    node.alternate.type = FriendQamColumn;
                    node.alternate.elementType = FriendQamColumn;
                }
            }
        }
        arrays.forEach((tabs) => arrangeQamTabs(tabs));
    }
    catch (e) { }
}
function applyQamTab(settings) {
    currentSettings = normalizeSettings(settings);
    installQamOrderPatch();
    try {
        tabsHook.removeById(QAM_TAB_ID);
    }
    catch (e) { }
    refreshMountedQamEntries();
    qamTabArrays.forEach((tabs) => arrangeQamTabs(tabs));
    window.dispatchEvent(new CustomEvent("friend-activity-qam-placement"));
}
function findNavigationNode(target) {
    try {
        const fiberKey = Object.keys(target).find((key) => key.startsWith("__reactFiber"));
        let fiber = fiberKey ? target[fiberKey] : null;
        for (let i = 0; fiber && i < 10; i++, fiber = fiber.return) {
            if (fiber.memoizedProps?.node?.m_element === target) {
                return fiber.memoizedProps.node;
            }
        }
    }
    catch (e) { }
    try {
        const trees = typeof DFL !== "undefined"
            ? DFL.getGamepadNavigationTrees?.() || []
            : [];
        let bestNode = null;
        let bestDepth = -1;
        const visit = (node, depth, seen) => {
            if (!node || seen.has(node) || depth > 80)
                return;
            seen.add(node);
            if (node.m_element === target && depth > bestDepth) {
                bestNode = node;
                bestDepth = depth;
            }
            const children = node.m_rgChildren || [];
            children.forEach((child) => visit(child, depth + 1, seen));
        };
        trees.forEach((tree) => visit(tree?.m_Root, 0, new Set()));
        return bestNode;
    }
    catch (e) {
        return null;
    }
}
function focusElement(target, button, sourceNode) {
    try {
        const ownerDocument = sourceNode?.m_element?.ownerDocument || target.ownerDocument || document;
        const node = findNavigationNode(target);
        if (node?.BTakeFocus) {
            node.BTakeFocus(0, button);
            return true;
        }
        target.focus({ preventScroll: true });
        return ownerDocument.activeElement === target;
    }
    catch (e) {
        return false;
    }
}
function focusFriendElement(selector, button, sourceNode) {
    try {
        const ownerDocument = sourceNode?.m_element?.ownerDocument || document;
        const elements = Array.from(ownerDocument.querySelectorAll(selector));
        const target = elements.find((element) => {
            const rect = element.getBoundingClientRect();
            return rect.width > 0 && rect.height > 0;
        });
        return target ? focusElement(target, button, sourceNode) : false;
    }
    catch (e) {
        return false;
    }
}
const analogScrollState = {
    leftX: 0,
    leftY: 0,
    rightX: 0,
    rightY: 0,
    updated: 0,
    testUntil: 0,
};
const analogHomeVisibility = new Map();
const analogDpadActive = new Set();
const analogStickDirectionActive = new Set();
let analogInputPatchCleanup = null;
function analogHomeVisible() {
    return Array.from(analogHomeVisibility.values()).some(Boolean);
}
function updateAnalogScrollState(payload, holdMs = 0) {
    const number = (value) => Number.isFinite(Number(value)) ? Math.max(-1, Math.min(1, Number(value))) : 0;
    analogScrollState.leftX = number(payload?.leftX);
    analogScrollState.leftY = number(payload?.leftY);
    analogScrollState.rightX = number(payload?.rightX);
    analogScrollState.rightY = number(payload?.rightY);
    analogScrollState.updated = performance.now();
    analogScrollState.testUntil =
        holdMs > 0 ? analogScrollState.updated + holdMs : 0;
    window.__friendActivityAnalogState = { ...analogScrollState };
}
function analogStateFresh() {
    const now = performance.now();
    return now - analogScrollState.updated < 300 || now < analogScrollState.testUntil;
}
function shouldSuppressAnalogDirection(button) {
    if (!analogHomeVisible() || !analogStateFresh())
        return false;
    const vertical = Math.max(Math.abs(analogScrollState.leftY), Math.abs(analogScrollState.rightY)) > 0.32 ||
        analogStickDirectionActive.has(20) ||
        analogStickDirectionActive.has(21);
    const horizontal = Math.abs(analogScrollState.leftX) > 0.32 ||
        analogStickDirectionActive.has(22) ||
        analogStickDirectionActive.has(23);
    if ((button === 9 || button === 10) && vertical) {
        return !analogDpadActive.has(4) && !analogDpadActive.has(6);
    }
    if ((button === 11 || button === 12) && horizontal) {
        return !analogDpadActive.has(5) && !analogDpadActive.has(7);
    }
    return false;
}
function installAnalogInputPatch() {
    if (analogInputPatchCleanup)
        return;
    const cleanups = [];
    try {
        const registration = SteamClient?.Input?.RegisterForControllerInputMessages?.((_controller, button, pressed) => {
            if (button >= 4 && button <= 7) {
                if (pressed)
                    analogDpadActive.add(button);
                else
                    analogDpadActive.delete(button);
            }
            if (button >= 20 && button <= 23) {
                if (pressed)
                    analogStickDirectionActive.add(button);
                else
                    analogStickDirectionActive.delete(button);
            }
        });
        if (registration?.Unregister) {
            cleanups.push(() => registration.Unregister());
        }
    }
    catch (e) { }
    try {
        const controller = typeof DFL !== "undefined" ? DFL.getFocusNavController?.() : null;
        const sources = controller?.m_rgGamepadInputSources || [];
        sources.forEach((source) => {
            if (!source || source.__friendActivityAnalogPatch === PLUGIN_VERSION)
                return;
            const originalDown = source.OnButtonDown;
            const originalUp = source.OnButtonUp;
            const originalDispatch = source.DispatchButtonDown;
            if (typeof originalDown !== "function" ||
                typeof originalUp !== "function" ||
                typeof originalDispatch !== "function") {
                return;
            }
            const swallowed = new Set();
            const down = function (button, ...args) {
                if (shouldSuppressAnalogDirection(button)) {
                    swallowed.add(button);
                    return;
                }
                swallowed.delete(button);
                return originalDown.call(this, button, ...args);
            };
            const up = function (button, ...args) {
                if (swallowed.has(button)) {
                    swallowed.delete(button);
                    return;
                }
                return originalUp.call(this, button, ...args);
            };
            const dispatch = function (button, repeat, ...args) {
                if (repeat && shouldSuppressAnalogDirection(button))
                    return;
                return originalDispatch.call(this, button, repeat, ...args);
            };
            source.OnButtonDown = down;
            source.OnButtonUp = up;
            source.DispatchButtonDown = dispatch;
            source.__friendActivityAnalogPatch = PLUGIN_VERSION;
            cleanups.push(() => {
                if (source.OnButtonDown === down)
                    source.OnButtonDown = originalDown;
                if (source.OnButtonUp === up)
                    source.OnButtonUp = originalUp;
                if (source.DispatchButtonDown === dispatch) {
                    source.DispatchButtonDown = originalDispatch;
                }
                if (source.__friendActivityAnalogPatch === PLUGIN_VERSION) {
                    delete source.__friendActivityAnalogPatch;
                }
            });
        });
    }
    catch (e) { }
    analogInputPatchCleanup = () => {
        cleanups.splice(0).forEach((cleanup) => {
            try {
                cleanup();
            }
            catch (e) { }
        });
        analogInputPatchCleanup = null;
    };
}
function removeAnalogInputPatch() {
    analogInputPatchCleanup?.();
    analogDpadActive.clear();
    analogStickDirectionActive.clear();
    updateAnalogScrollState({ leftX: 0, leftY: 0, rightX: 0, rightY: 0 });
}
function findDeckyBackButton(ownerDocument) {
    const documents = [];
    const addDocument = (doc) => {
        if (doc && !documents.includes(doc))
            documents.push(doc);
    };
    addDocument(ownerDocument);
    addDocument(document);
    try {
        const trees = typeof DFL !== "undefined"
            ? DFL.getGamepadNavigationTrees?.() || []
            : [];
        trees.forEach((tree) => addDocument(tree?.m_Root?.m_element?.ownerDocument));
    }
    catch (e) { }
    for (const doc of documents) {
        const headers = Array.from(doc.querySelectorAll(".friend-activity-header-decky"));
        for (const header of headers) {
            const back = header.parentElement?.querySelector(":scope > button");
            if (back)
                return back;
        }
    }
    return null;
}
function focusDeckyBackButton(sourceNode) {
    try {
        const ownerDocument = sourceNode?.m_element?.ownerDocument || document;
        const back = findDeckyBackButton(ownerDocument);
        return back ? focusElement(back, 9, sourceNode) : false;
    }
    catch (e) {
        return false;
    }
}
const doAction = callable("do_action");
let hiddenView = null;
function ensureHiddenView() {
    if (hiddenView)
        return;
    try {
        hiddenView = SteamClient.BrowserView.Create({
            parentPopupBrowserID: SteamClient.Browser.GetBrowserID(),
            strUserAgentIdentifier: "Valve Steam Client",
            strInitialURL: "https://steamcommunity.com/my/home/",
            strName: "FriendActivityDecky",
            bOnlyAllowTrustedPopups: true,
            bPreventCloseFromJavascript: false,
        });
        if (hiddenView && hiddenView.SetVisible)
            hiddenView.SetVisible(false);
    }
    catch (e) {
        hiddenView = null;
    }
}
function destroyHiddenView() {
    if (!hiddenView)
        return;
    try {
        hiddenView.SetVisible(false);
        SteamClient.BrowserView.Destroy(hiddenView);
    }
    catch (e) {
        // abaikan, view akan dibersihkan Steam
    }
    hiddenView = null;
}
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
function Avatar(props) {
    const [failed, setFailed] = SP_REACT.useState(false);
    SP_REACT.useEffect(() => setFailed(false), [props.src]);
    const initial = (props.name || "?").trim().charAt(0).toUpperCase() || "?";
    if (!props.src || failed) {
        return (SP_JSX.jsx("div", { style: {
                width: `${props.size}px`,
                height: `${props.size}px`,
                borderRadius: "4px",
                background: "rgba(255,255,255,0.14)",
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
                fontWeight: 700,
                fontSize: `${Math.max(11, Math.round(props.size * 0.45))}px`,
                flexShrink: 0,
            }, children: initial }));
    }
    return (SP_JSX.jsx("img", { src: props.src, alt: "", onError: () => setFailed(true), style: {
            width: `${props.size}px`,
            height: `${props.size}px`,
            borderRadius: "4px",
            objectFit: "cover",
            display: "block",
            flexShrink: 0,
            background: "rgba(255,255,255,0.08)",
        } }));
}
function activityText(item) {
    let text = (item.headline || "").trim();
    const author = (item.author || "").trim();
    if (author && text.toLowerCase().startsWith(author.toLowerCase())) {
        text = text.slice(author.length).replace(/^[\s:.-]+/, "").trim();
    }
    return text;
}
function paragraphs(text) {
    return (text || "")
        .split(/\n{2,}/)
        .map((part) => part.trim())
        .filter(Boolean);
}
function fillTemplate(template, values) {
    return Object.entries(values).reduce((text, [key, value]) => text.replace(`{${key}}`, value), template);
}
function isGenericVotersText(text) {
    return /^(?:[0-9][0-9.,]*\s+(?:orang\s+lainnya|orang)\s+menyukai\s+ini|[0-9][0-9.,]*\s+orang\s+memberi\s+rate\s+up|[0-9][0-9.,]*\s+(?:other\s+people|people|others)\s+(?:rated\s+this\s+up|like\s+this)|[0-9][0-9.,]*\s+(?:suka|like|likes))\.?$/i.test((text || "").trim());
}
function initialVotersText(item, t) {
    if (item.voters)
        return item.voters;
    if (item.vote?.kind === "announcement" &&
        item.voteCount !== null &&
        item.voteCount > 0) {
        // Teks ini berada di bawah tombol Tutup dan memang harus tampil.
        // Ekor angka Suka di caption sudah dibersihkan parser backend.
        return item.voteCount === 1
            ? t.voterOne
            : fillTemplate(t.voterMany, { count: String(item.voteCount) });
    }
    return "";
}
function updatedVotersText(item, currentText, desired, nextCount, ownerName, t) {
    if (item.vote?.kind === "review" && nextCount !== null) {
        if (nextCount <= 0)
            return t.reviewNone;
        if (nextCount === 1)
            return t.reviewOne;
        return fillTemplate(t.reviewMany, { count: String(nextCount) });
    }
    if (nextCount !== null && nextCount <= 0)
        return "";
    if (item.vote?.kind === "announcement" &&
        (!currentText || isGenericVotersText(currentText)) &&
        nextCount !== null &&
        nextCount > 0) {
        return nextCount === 1
            ? t.voterOne
            : fillTemplate(t.voterMany, { count: String(nextCount) });
    }
    if (!currentText) {
        if (!desired)
            return "";
        if (ownerName) {
            return fillTemplate(t.voterOneOwner, { owner: ownerName });
        }
        return t.voterOne;
    }
    let text = currentText;
    if (nextCount !== null) {
        if (/^\s*[0-9][0-9.,]*/.test(text)) {
            text = text.replace(/^\s*[0-9][0-9.,]*/, String(nextCount));
        }
        else if (item.vote?.kind === "announcement") {
            text =
                nextCount === 1
                    ? t.voterOne
                    : fillTemplate(t.voterMany, { count: String(nextCount) });
        }
    }
    const owner = ownerName.trim();
    if (!owner)
        return text;
    if (desired) {
        if (text.includes(owner))
            return text;
        if (text.includes("termasuk ")) {
            return text.replace("termasuk ", `termasuk ${owner}, `);
        }
        if (text.includes("including ")) {
            return text.replace("including ", `including ${owner}, `);
        }
        return text;
    }
    const escaped = owner.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
    text = text
        .replace(new RegExp(`termasuk ${escaped},\\s*`), "termasuk ")
        .replace(new RegExp(`including ${escaped},\\s*`), "including ")
        .replace(new RegExp(`,\\s*dan ${escaped}(?=\\s|$)`), "")
        .replace(new RegExp(`\\s+dan ${escaped}(?=\\s|$)`), "")
        .replace(new RegExp(`,\\s*and ${escaped}(?=\\s|$)`), "")
        .replace(new RegExp(`\\s+and ${escaped}(?=\\s|$)`), "")
        .replace(new RegExp(`,\\s*${escaped}(?=,|\\s|$)`), "")
        .replace(/\s*,\s*termasuk\s*$/, "")
        .replace(/\s*,\s*including\s*$/, "")
        .replace(/\s+/g, " ")
        .trim();
    return text;
}
function SquareGameLogo(props) {
    const [stage, setStage] = SP_REACT.useState(0);
    SP_REACT.useEffect(() => setStage(0), [props.appid, props.iconUrl]);
    const capsule = props.appid
        ? `https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/${props.appid}/capsule_231x87.jpg`
        : "";
    const src = stage === 0 && props.iconUrl ? props.iconUrl : capsule;
    const showImage = Boolean(props.appid && src && stage < 2);
    return (SP_JSX.jsx("span", { style: {
            width: `${props.size}px`,
            height: `${props.size}px`,
            flexShrink: 0,
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            overflow: "hidden",
            borderRadius: `${props.radius ?? 6}px`,
            background: showImage ? "transparent" : "rgba(255,255,255,0.09)",
        }, children: showImage ? (SP_JSX.jsx("img", { src: src, alt: props.name || "", draggable: false, onError: () => setStage((value) => value + (props.iconUrl && value === 0 ? 1 : 2)), style: {
                width: `${props.size}px`,
                height: `${props.size}px`,
                display: "block",
                objectFit: "cover",
                objectPosition: "center",
                borderRadius: `${props.radius ?? 6}px`,
            } })) : (SP_JSX.jsx(FaTag, { size: Math.max(14, Math.round(props.size * 0.44)) })) }));
}
function TagMenuLabel(props) {
    return (SP_JSX.jsxs("span", { style: {
            display: "flex",
            alignItems: "center",
            gap: "10px",
            minWidth: 0,
            width: "100%",
        }, children: [SP_JSX.jsx(SquareGameLogo, { appid: props.app?.appid, iconUrl: props.app?.iconUrl, name: props.name, size: 32, radius: 16 }), SP_JSX.jsx("span", { style: {
                    minWidth: 0,
                    overflow: "hidden",
                    textOverflow: "ellipsis",
                    whiteSpace: "nowrap",
                }, children: props.name })] }));
}
function TagSearchModal(props) {
    const [query, setQuery] = SP_REACT.useState("");
    const [catalog, setCatalog] = SP_REACT.useState([]);
    const [searching, setSearching] = SP_REACT.useState(false);
    const [searchFailed, setSearchFailed] = SP_REACT.useState(false);
    const requestRef = SP_REACT.useRef(0);
    SP_REACT.useEffect(() => {
        const term = query.trim();
        const request = ++requestRef.current;
        if (term.length < 2) {
            setCatalog([]);
            setSearching(false);
            setSearchFailed(false);
            return;
        }
        setSearching(true);
        const timer = setTimeout(async () => {
            try {
                const result = await searchGames(term, props.language);
                if (request !== requestRef.current)
                    return;
                setCatalog(result.apps || []);
                setSearchFailed(!result.ok);
            }
            catch (e) {
                if (request !== requestRef.current)
                    return;
                setCatalog([]);
                setSearchFailed(true);
            }
            finally {
                if (request === requestRef.current)
                    setSearching(false);
            }
        }, 450);
        return () => clearTimeout(timer);
    }, [query, props.language]);
    const term = query.trim().toLowerCase();
    const local = term
        ? props.apps.filter((app) => app.name.toLowerCase().includes(term))
        : props.apps;
    const seen = new Set(local.map((app) => app.appid));
    const results = [
        ...local,
        ...catalog.filter((app) => !seen.has(app.appid)),
    ].slice(0, 30);
    const RowButton = DFL.DialogButtonSecondary;
    const choose = (app) => {
        props.onSelect(app);
        props.onClose();
    };
    const rowStyle = (selected) => ({
        width: "100%",
        minHeight: "48px",
        height: "48px",
        padding: "7px 12px",
        margin: "0 0 6px",
        textAlign: "left",
        justifyContent: "flex-start",
        background: selected
            ? "rgba(88, 166, 255, 0.32)"
            : "rgba(255,255,255,0.08)",
    });
    return (SP_JSX.jsxs(DFL.ModalRoot, { onCancel: () => props.onClose(), bAllowFullSize: true, modalClassName: "friend-activity-tag-popup", children: [SP_JSX.jsx("style", { children: `.friend-activity-tag-popup .DialogContent { width: min(360px, calc(100vw - 32px)) !important; max-width: calc(100vw - 32px) !important; min-width: 0 !important; padding: 20px 16px !important; box-sizing: border-box !important; } .friend-activity-tag-popup .DialogContent_InnerWidth, .friend-activity-tag-popup .DialogContent_InnerWidth > form { width: 100% !important; max-width: 100% !important; box-sizing: border-box !important; }` }), SP_JSX.jsxs(DFL.Focusable, { "flow-children": "column", noFocusRing: true, onCancel: () => props.onClose(), style: {
                    width: "100%",
                    maxWidth: "100%",
                    boxSizing: "border-box",
                }, children: [SP_JSX.jsx("div", { style: {
                            fontSize: "19px",
                            fontWeight: 800,
                            lineHeight: "28px",
                            marginBottom: "10px",
                        }, children: props.t.tagGame }), SP_JSX.jsx(DFL.TextField, { "aria-label": props.t.searchGames, placeholder: props.t.searchGames, value: query, onChange: (e) => setQuery(e.target.value) }), SP_JSX.jsxs(DFL.Focusable, { "flow-children": "column", noFocusRing: true, style: {
                            maxHeight: "46vh",
                            overflowY: "auto",
                            paddingRight: "4px",
                            marginTop: "10px",
                        }, children: [SP_JSX.jsx(RowButton, { onClick: () => choose(null), onActivate: () => choose(null), style: rowStyle(props.selectedAppid === "0"), children: SP_JSX.jsx(TagMenuLabel, { name: props.t.noTag }) }), results.map((app) => (SP_JSX.jsx(RowButton, { onClick: () => choose(app), onActivate: () => choose(app), style: rowStyle(props.selectedAppid === app.appid), children: SP_JSX.jsx(TagMenuLabel, { app: app, name: app.name }) }, app.appid))), searching ? (SP_JSX.jsx("div", { style: { fontSize: "12px", opacity: 0.8, padding: "8px 2px" }, children: props.t.searching })) : null, !searching && term && !results.length ? (SP_JSX.jsx("div", { style: { fontSize: "12px", opacity: 0.8, padding: "8px 2px" }, children: props.t.noSearchResults })) : null, searchFailed ? (SP_JSX.jsx("div", { style: { fontSize: "12px", opacity: 0.8, padding: "8px 2px" }, children: props.t.noSearchResults })) : null] }), SP_JSX.jsx(DFL.ButtonItem, { layout: "below", onClick: () => props.onClose(), children: props.t.back })] })] }));
}
function IconAction(props) {
    const [focused, setFocused] = SP_REACT.useState(false);
    const lastActivate = SP_REACT.useRef(0);
    const activate = (event) => {
        if (props.disabled)
            return;
        const now = Date.now();
        if (now - lastActivate.current < 350)
            return;
        lastActivate.current = now;
        props.onClick(event);
    };
    const ActionButton = DFL.DialogButtonSecondary;
    return (SP_JSX.jsx(ActionButton, { className: props.className, "aria-label": props.label, title: props.label, "aria-pressed": Boolean(props.active), disabled: Boolean(props.disabled), onActivate: activate, onClick: activate, onFocus: () => setFocused(true), onBlur: () => setFocused(false), style: {
            boxShadow: focused
                ? "0 0 0 2px #ffffff"
                : props.rate && props.active
                    ? "inset 0 0 0 1px rgba(255,255,255,0.55), 0 0 10px rgba(26,159,255,0.45)"
                    : "none",
            minWidth: "36px",
            width: props.compact ? "36px" : "fit-content",
            maxWidth: props.compact ? "36px" : "fit-content",
            height: "36px",
            minHeight: "36px",
            padding: props.compact ? "0" : "0 10px",
            margin: "0",
            flexGrow: 0,
            flexShrink: 0,
            flexBasis: "auto",
            borderRadius: "18px",
            overflow: props.image ? "hidden" : undefined,
            background: props.rate && props.active
                ? "#1a9fff"
                : props.active
                    ? "rgba(88, 166, 255, 0.32)"
                    : "rgba(255,255,255,0.09)",
            backgroundColor: props.rate && props.active ? "#1a9fff" : undefined,
            color: props.rate && props.active ? "#ffffff" : props.active ? "#9ecbff" : "inherit",
            fontSize: "13px",
            fontWeight: 700,
            opacity: props.disabled ? 0.55 : 1,
        }, children: SP_JSX.jsx("span", { style: {
                pointerEvents: "none",
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
                gap: "5px",
            }, children: props.children }) }));
}
function HeaderTitle(props) {
    const [settingsOpen, setSettingsOpen] = SP_REACT.useState(false);
    const [language, setLanguage] = SP_REACT.useState(resolvedLanguage(currentSettings));
    SP_REACT.useEffect(() => {
        const onOpen = (event) => {
            const detail = event.detail || {};
            const variant = props.variant === "qam" ? "qam" : "decky";
            if (detail.variant && detail.variant !== variant)
                return;
            setSettingsOpen(Boolean(detail.open ?? detail));
        };
        const onSettings = (event) => {
            const saved = event.detail;
            if (saved)
                setLanguage(resolvedLanguage(normalizeSettings(saved)));
        };
        window.addEventListener("friend-activity-settings-open", onOpen);
        window.addEventListener("friend-activity-settings", onSettings);
        return () => {
            window.removeEventListener("friend-activity-settings-open", onOpen);
            window.removeEventListener("friend-activity-settings", onSettings);
        };
    }, [props.variant]);
    SP_REACT.useEffect(() => {
        if (props.variant === "qam")
            return;
        let patchedNode = null;
        let patchedElement = null;
        let originalOnMoveDown = undefined;
        const handler = (_event, node) => focusFriendElement(".friend-activity-settings-gear", 10, node || patchedNode);
        const buttonListener = (event) => {
            if (event.detail?.button !== 10)
                return;
            event.preventDefault();
            event.stopPropagation();
            event.stopImmediatePropagation();
            handler(event, patchedNode);
        };
        const install = () => {
            const back = findDeckyBackButton(document);
            const node = back ? findNavigationNode(back) : null;
            if (!back || !node?.m_Properties)
                return;
            if (patchedElement && patchedElement !== back) {
                patchedElement.removeEventListener("vgp_onbuttondown", buttonListener, true);
                patchedElement = null;
            }
            if (patchedNode && patchedNode !== node) {
                if (patchedNode.m_Properties?.onMoveDown === handler) {
                    patchedNode.m_Properties.onMoveDown = originalOnMoveDown;
                }
                patchedNode = null;
            }
            if (!patchedNode) {
                patchedNode = node;
                originalOnMoveDown = node.m_Properties.onMoveDown;
            }
            if (node.m_Properties.onMoveDown !== handler) {
                node.m_Properties.onMoveDown = handler;
            }
            if (patchedElement !== back) {
                patchedElement = back;
                back.addEventListener("vgp_onbuttondown", buttonListener, true);
            }
        };
        install();
        const timer = window.setInterval(install, 500);
        return () => {
            window.clearInterval(timer);
            patchedElement?.removeEventListener("vgp_onbuttondown", buttonListener, true);
            if (patchedNode?.m_Properties?.onMoveDown === handler) {
                patchedNode.m_Properties.onMoveDown = originalOnMoveDown;
            }
        };
    }, [props.variant, settingsOpen]);
    const HeaderFocusable = DFL.Focusable;
    const canTakeFocusWhenVisible = (node) => {
        const element = node?.m_element;
        return Boolean(element && element.getBoundingClientRect().width > 0);
    };
    const strings = STR[language] || STR.id;
    const isQam = props.variant === "qam";
    const compactDeckyBack = settingsOpen && !isQam;
    const GearButton = DFL.DialogButtonSecondary;
    const headerButton = (SP_JSX.jsx(GearButton, { className: "friend-activity-settings-gear", fnCanTakeFocus: canTakeFocusWhenVisible, ...(!isQam
            ? {
                onMoveUp: (_event, node) => focusDeckyBackButton(node),
            }
            : {}), onMoveDown: (_event, node) => {
            return focusFriendElement(settingsOpen
                ? ".friend-activity-language-row button.DialogButton"
                : ".friend-activity-status-field input", 10, node);
        }, "aria-label": settingsOpen ? strings.back : strings.settings, title: settingsOpen ? strings.back : strings.settings, "aria-pressed": settingsOpen, onClick: () => window.dispatchEvent(new CustomEvent("friend-activity-toggle-settings")), style: {
            width: compactDeckyBack ? "32px" : "40px",
            minWidth: compactDeckyBack ? "32px" : "40px",
            height: compactDeckyBack ? "24px" : "28px",
            minHeight: compactDeckyBack ? "24px" : "28px",
            padding: compactDeckyBack ? "7px 9px" : "10px 12px",
            margin: "0",
            flexShrink: 0,
        }, children: settingsOpen ? (SP_JSX.jsx(FaArrowLeft, { size: compactDeckyBack ? 13 : 16, style: {
                marginTop: compactDeckyBack ? "-3px" : "-4px",
                display: "block",
            } })) : (SP_JSX.jsx(BsGearFill, { size: 16, style: { marginTop: "-4px", display: "block" } })) }));
    const subheaderTextStyle = isQam
        ? {
            fontSize: "13px",
            lineHeight: "18px",
            fontWeight: 650,
            color: "rgba(255,255,255,0.92)",
        }
        : {
            flex: "1 1 auto",
            minWidth: 0,
            textAlign: "left",
            fontSize: "13px",
            lineHeight: "18px",
            fontWeight: 650,
            color: "rgba(255,255,255,0.92)",
        };
    return (SP_JSX.jsxs(HeaderFocusable, { className: `friend-activity-header friend-activity-header-${props.variant || "decky"}`, "flow-children": "column", noFocusRing: true, fnCanTakeFocus: canTakeFocusWhenVisible, style: isQam
            ? {
                display: "flex",
                flexDirection: "column",
                width: "100%",
            }
            : {
                display: "flex",
                flexDirection: "column",
                flex: "1 1 auto",
                alignSelf: "stretch",
                boxSizing: "border-box",
                width: "100%",
                minWidth: 0,
                gap: "6px",
            }, children: [isQam ? (SP_JSX.jsx("div", { className: DFL.staticClasses.Title, children: "Friend Activity" })) : (SP_JSX.jsxs(SP_JSX.Fragment, { children: [SP_JSX.jsx("style", { children: `div:has(> .friend-activity-header-decky) > button { transform: translateY(-18px); }` }), SP_JSX.jsx("div", { className: DFL.staticClasses.Title, style: {
                            display: "block",
                            boxSizing: "border-box",
                            width: "100%",
                            minWidth: 0,
                            margin: 0,
                            padding: "6px 0 0",
                            textAlign: "left",
                        }, children: "Friend Activity" })] })), SP_JSX.jsx(HeaderFocusable, { "flow-children": "row", noFocusRing: true, fnCanTakeFocus: canTakeFocusWhenVisible, style: isQam
                    ? {
                        display: "flex",
                        alignItems: "center",
                        justifyContent: settingsOpen
                            ? "flex-start"
                            : "space-between",
                        gap: settingsOpen ? "8px" : "0",
                        boxSizing: "border-box",
                        width: "100%",
                        minHeight: "32px",
                        padding: settingsOpen
                            ? "2px 12px 4px"
                            : "2px 34px 4px 12px",
                    }
                    : {
                        display: "flex",
                        alignItems: "center",
                        justifyContent: "flex-start",
                        gap: "8px",
                        boxSizing: "border-box",
                        width: "calc(100% + 43px)",
                        minWidth: 0,
                        minHeight: "32px",
                        marginLeft: "-43px",
                        padding: "2px 0 6px",
                    }, children: settingsOpen ? (SP_JSX.jsxs(SP_JSX.Fragment, { children: [headerButton, SP_JSX.jsx("div", { style: subheaderTextStyle, children: strings.settings })] })) : (SP_JSX.jsxs(SP_JSX.Fragment, { children: [SP_JSX.jsx("div", { style: subheaderTextStyle, children: strings.home }), headerButton] })) })] }));
}
function NavBlock(props) {
    const [focused, setFocused] = SP_REACT.useState(false);
    return (SP_JSX.jsx(DFL.Focusable, { "aria-label": props.label, noFocusRing: true, onActivate: () => { }, onClick: () => { }, onFocus: () => setFocused(true), onBlur: () => setFocused(false), style: {
            ...(props.style || {}),
            borderRadius: "8px",
            boxShadow: focused ? "0 0 0 2px rgba(255,255,255,0.85)" : "none",
            background: focused ? "rgba(255,255,255,0.05)" : "transparent",
        }, children: props.children }));
}
let lastGameStoreOpen = 0;
function openGameStore(appid) {
    if (!appid || !/^\d+$/.test(appid))
        return;
    const now = Date.now();
    if (now - lastGameStoreOpen < 700)
        return;
    lastGameStoreOpen = now;
    DFL.Navigation.NavigateToSteamWeb(`https://store.steampowered.com/app/${appid}/`);
    DFL.Navigation.CloseSideMenus();
}
function GameLink(props) {
    const [focused, setFocused] = SP_REACT.useState(false);
    if (!props.appid || !/^\d+$/.test(props.appid)) {
        return SP_JSX.jsx("span", { style: props.style, children: props.children || props.name });
    }
    const open = () => openGameStore(props.appid);
    return (SP_JSX.jsx(DFL.Focusable, { className: "friend-activity-game-link", "data-appid": props.appid, "data-game-name": props.name, "aria-label": `${props.openStoreText}: ${props.name}`, title: `${props.openStoreText}: ${props.name}`, noFocusRing: true, onActivate: open, onClick: open, onFocus: () => setFocused(true), onBlur: () => setFocused(false), style: {
            display: "inline-flex",
            verticalAlign: "baseline",
            padding: "1px 3px",
            margin: "-1px -3px",
            borderRadius: "5px",
            cursor: "pointer",
            color: "#66c0f4",
            fontWeight: 650,
            textDecoration: "underline",
            textDecorationColor: "rgba(102,192,244,0.45)",
            textUnderlineOffset: "2px",
            boxShadow: focused ? "0 0 0 2px rgba(255,255,255,0.92)" : "none",
            background: focused ? "rgba(26,159,255,0.16)" : "transparent",
            ...(props.style || {}),
        }, children: props.children || props.name }));
}
function safeExternalUrl(value) {
    try {
        const raw = String(value || "").trim();
        if (!raw || raw.length > 2048 || /[\s\x00-\x1f\x7f]/.test(raw))
            return "";
        const url = new URL(raw.startsWith("www.") ? `https://${raw}` : raw);
        if ((url.protocol !== "http:" && url.protocol !== "https:") ||
            !url.hostname ||
            url.username ||
            url.password) {
            return "";
        }
        return url.toString();
    }
    catch (e) {
        return "";
    }
}
let lastExternalLinkOpen = 0;
let pendingProfileRestore = null;
const profileRestoreDocuments = new Set();
function savePendingProfileRestore() {
    try {
        if (pendingProfileRestore) {
            window.localStorage.setItem("friend-activity-profile-restore", JSON.stringify(pendingProfileRestore));
        }
        else {
            window.localStorage.removeItem("friend-activity-profile-restore");
        }
    }
    catch (e) { }
}
function loadPendingProfileRestore() {
    if (pendingProfileRestore)
        return pendingProfileRestore;
    try {
        const raw = window.localStorage.getItem("friend-activity-profile-restore");
        if (raw)
            pendingProfileRestore = JSON.parse(raw);
    }
    catch (e) { }
    return pendingProfileRestore;
}
function restorePendingProfile() {
    const pending = loadPendingProfileRestore();
    if (!pending)
        return;
    if (Date.now() - pending.openedAt > 10 * 60 * 1000) {
        pendingProfileRestore = null;
        savePendingProfileRestore();
        return;
    }
    const documents = new Set([document, ...profileRestoreDocuments]);
    const candidates = Array.from(documents).flatMap((doc) => Array.from(doc.querySelectorAll(".friend-activity-profile-link")));
    const target = candidates.find((element) => {
        const rect = element.getBoundingClientRect();
        return (element.dataset.profileUrl === pending.url &&
            element.dataset.profileName === pending.name &&
            element.textContent?.trim() === pending.text &&
            rect.width > 0 &&
            rect.height > 0);
    });
    if (!target) {
        if (!pending.seenHidden) {
            pending.seenHidden = true;
            savePendingProfileRestore();
        }
        return;
    }
    if (!pending.seenHidden || Date.now() - pending.openedAt < 1200)
        return;
    const scrollers = [];
    let ancestor = target.parentElement;
    while (ancestor) {
        if (ancestor.scrollHeight > ancestor.clientHeight + 20) {
            scrollers.push(ancestor);
        }
        ancestor = ancestor.parentElement;
    }
    const scroller = scrollers.sort((a, b) => b.clientHeight - a.clientHeight)[0] || null;
    pendingProfileRestore = null;
    savePendingProfileRestore();
    const restore = (force = false) => {
        if (!target.isConnected)
            return;
        if (!force) {
            const focused = target.ownerDocument.querySelector(".gpfocus");
            if (focused && focused !== target)
                return;
        }
        if (scroller?.isConnected)
            scroller.scrollTop = pending.scrollTop;
        focusElement(target, 10);
        target.focus({ preventScroll: true });
        if (scroller?.isConnected)
            scroller.scrollTop = pending.scrollTop;
    };
    restore(true);
    window.setTimeout(() => restore(true), 80);
    window.setTimeout(() => restore(true), 300);
    window.setTimeout(() => restore(false), 800);
    window.setTimeout(() => restore(false), 1500);
    window.setTimeout(() => restore(false), 2500);
}
let pendingExternalLinkRestore = null;
function restoreExternalLinkFocus() {
    const pending = pendingExternalLinkRestore;
    if (!pending)
        return;
    pendingExternalLinkRestore = null;
    window.clearInterval(pending.timer);
    const restore = () => {
        pending.scrollers.forEach((entry) => {
            if (entry.element.isConnected) {
                entry.element.scrollTop = entry.top;
                entry.element.scrollLeft = entry.left;
            }
        });
        if (pending.opener.isConnected) {
            focusElement(pending.opener, 10);
            pending.scrollers.forEach((entry) => {
                if (entry.element.isConnected) {
                    entry.element.scrollTop = entry.top;
                    entry.element.scrollLeft = entry.left;
                }
            });
        }
    };
    restore();
    window.setTimeout(restore, 80);
    window.setTimeout(restore, 300);
}
function openExternalLink(value, opener) {
    const url = safeExternalUrl(value);
    if (!url)
        return;
    const now = Date.now();
    if (now - lastExternalLinkOpen < 700)
        return;
    lastExternalLinkOpen = now;
    const target = opener ||
        (document.activeElement instanceof HTMLElement
            ? document.activeElement
            : null);
    if (target) {
        const scrollers = [];
        let node = target;
        while (node) {
            if (node.scrollHeight > node.clientHeight ||
                node.scrollWidth > node.clientWidth) {
                scrollers.push({
                    element: node,
                    top: node.scrollTop,
                    left: node.scrollLeft,
                });
            }
            node = node.parentElement;
        }
        if (pendingExternalLinkRestore) {
            window.clearInterval(pendingExternalLinkRestore.timer);
        }
        const pending = {
            opener: target,
            scrollers,
            openedAt: now,
            timer: 0,
        };
        pending.timer = window.setInterval(() => {
            const age = Date.now() - pending.openedAt;
            if (age > 10 * 60 * 1000 || !pending.opener.isConnected) {
                window.clearInterval(pending.timer);
                if (pendingExternalLinkRestore === pending) {
                    pendingExternalLinkRestore = null;
                }
                return;
            }
            const doc = pending.opener.ownerDocument;
            const rect = pending.opener.getBoundingClientRect();
            if (age > 1200 &&
                doc.hasFocus() &&
                rect.width > 0 &&
                rect.height > 0 &&
                pendingExternalLinkRestore === pending) {
                restoreExternalLinkFocus();
            }
        }, 350);
        pendingExternalLinkRestore = pending;
        if (target.ownerDocument) {
            profileRestoreDocuments.add(target.ownerDocument);
        }
        if (target.dataset.profileUrl) {
            pendingProfileRestore = {
                url: target.dataset.profileUrl,
                name: target.dataset.profileName || "",
                text: target.textContent?.trim() || "",
                scrollTop: Math.max(0, ...scrollers.map((entry) => entry.top)),
                openedAt: now,
                seenHidden: false,
            };
            savePendingProfileRestore();
            window.setTimeout(() => {
                const pending = loadPendingProfileRestore();
                if (pending && pending.openedAt === now && !pending.seenHidden) {
                    pending.seenHidden = true;
                    savePendingProfileRestore();
                    restorePendingProfile();
                }
            }, 1500);
        }
    }
    DFL.Navigation.NavigateToSteamWeb(url);
    DFL.Navigation.CloseSideMenus();
}
function ExternalLink(props) {
    const [focused, setFocused] = SP_REACT.useState(false);
    const linkRef = SP_REACT.useRef(null);
    const url = safeExternalUrl(props.url);
    if (!url)
        return SP_JSX.jsx("span", { children: props.children });
    const open = (event) => {
        const opener = event?.currentTarget ||
            linkRef.current ||
            (document.activeElement instanceof HTMLElement
                ? document.activeElement
                : null);
        openExternalLink(url, opener);
    };
    return (SP_JSX.jsx(DFL.Focusable, { ref: (element) => {
            linkRef.current = element;
        }, className: "friend-activity-external-link", "data-url": url, "aria-label": `${props.openLinkText}: ${url}`, title: url, noFocusRing: true, onActivate: open, onClick: open, onFocus: () => setFocused(true), onBlur: () => setFocused(false), style: {
            display: "inline-flex",
            verticalAlign: "baseline",
            maxWidth: "100%",
            padding: "1px 3px",
            margin: "-1px -3px",
            borderRadius: "5px",
            cursor: "pointer",
            color: "#66c0f4",
            fontWeight: 600,
            textDecoration: "underline",
            textDecorationColor: "rgba(102,192,244,0.5)",
            textUnderlineOffset: "2px",
            overflowWrap: "anywhere",
            wordBreak: "break-word",
            boxShadow: focused ? "0 0 0 2px rgba(255,255,255,0.92)" : "none",
            background: focused ? "rgba(26,159,255,0.16)" : "transparent",
        }, children: props.children }));
}
function safeProfileUrl(value) {
    try {
        const raw = String(value || "").trim();
        if (!raw || raw.length > 512 || /[\s\x00-\x1f\x7f]/.test(raw))
            return "";
        const url = new URL(raw, "https://steamcommunity.com/");
        if (url.protocol !== "https:" ||
            url.hostname !== "steamcommunity.com" ||
            url.username ||
            url.password ||
            !/^\/(?:profiles\/\d+|id\/[^/]+|groups\/[^/]+|gid\/\d+)\/?$/i.test(url.pathname)) {
            return "";
        }
        return `https://steamcommunity.com${url.pathname.replace(/\/$/, "")}/`;
    }
    catch (e) {
        return "";
    }
}
function ProfileLink(props) {
    const [focused, setFocused] = SP_REACT.useState(false);
    const linkRef = SP_REACT.useRef(null);
    const url = safeProfileUrl(props.url);
    if (!url)
        return SP_JSX.jsx("span", { style: props.style, children: props.children });
    const open = (event) => {
        const opener = event?.currentTarget ||
            linkRef.current ||
            (document.activeElement instanceof HTMLElement
                ? document.activeElement
                : null);
        openExternalLink(url, opener);
    };
    return (SP_JSX.jsx(DFL.Focusable, { ref: (element) => {
            linkRef.current = element;
            if (element?.ownerDocument) {
                profileRestoreDocuments.add(element.ownerDocument);
            }
        }, className: "friend-activity-profile-link", "data-profile-url": url, "data-profile-name": props.name, "aria-label": `${props.openProfileText}: ${props.name}`, title: `${props.openProfileText}: ${props.name}`, noFocusRing: true, onActivate: open, onClick: open, onFocus: () => setFocused(true), onBlur: () => setFocused(false), style: {
            display: "inline-flex",
            verticalAlign: "baseline",
            padding: "1px 3px",
            margin: "-1px -3px",
            borderRadius: "5px",
            cursor: "pointer",
            color: "inherit",
            textDecoration: "none",
            boxShadow: focused ? "0 0 0 2px rgba(255,255,255,0.92)" : "none",
            background: focused ? "rgba(26,159,255,0.16)" : "transparent",
            ...(props.style || {}),
        }, children: props.children }));
}
function trimRawUrl(value) {
    let url = value;
    while (/[.,;:!?]$/.test(url))
        url = url.slice(0, -1);
    const pairs = { ")": "(", "]": "[", "}": "{" };
    while (url && pairs[url[url.length - 1]]) {
        const close = url[url.length - 1];
        const open = pairs[close];
        const opens = url.split(open).length - 1;
        const closes = url.split(close).length - 1;
        if (closes <= opens)
            break;
        url = url.slice(0, -1);
    }
    return url;
}
function renderRichText(text, games, links, openStoreText, openLinkText, truncated = false) {
    const gameRefs = (games || [])
        .filter((game) => /^\d+$/.test(game.appid) && game.name.trim().length >= 2)
        .sort((a, b) => b.name.length - a.name.length);
    const bodyLinks = (links || [])
        .map((link) => ({ text: link.text.trim(), url: safeExternalUrl(link.url) }))
        .filter((link) => link.text && link.url)
        .sort((a, b) => b.text.length - a.text.length);
    if (!text)
        return text;
    const nodes = [];
    const usedLinks = new Set();
    let rest = text;
    let offset = 0;
    let key = 0;
    while (rest) {
        let best = null;
        const consider = (candidate) => {
            if (candidate.index < 0 || candidate.length <= 0)
                return;
            const atTruncatedEnd = truncated &&
                offset + candidate.index + candidate.length >= text.length - 3 &&
                text.endsWith("...");
            if (atTruncatedEnd)
                return;
            if (!best ||
                candidate.index < best.index ||
                (candidate.index === best.index &&
                    (candidate.length > best.length ||
                        (candidate.length === best.length &&
                            candidate.priority > best.priority)))) {
                best = candidate;
            }
        };
        for (const link of bodyLinks) {
            if (usedLinks.has(link))
                continue;
            const index = rest.indexOf(link.text);
            consider({
                index,
                length: link.text.length,
                priority: 3,
                link,
                node: (SP_JSX.jsx(ExternalLink, { url: link.url, openLinkText: openLinkText, children: link.text }, `link-${key}-${link.url}`)),
            });
        }
        const rawUrlPattern = /\b(?:https?:\/\/|www\.)[^\s<>"']+/gi;
        let rawMatch;
        while ((rawMatch = rawUrlPattern.exec(rest))) {
            const label = trimRawUrl(rawMatch[0]);
            const url = safeExternalUrl(label);
            if (!url)
                continue;
            consider({
                index: rawMatch.index,
                length: label.length,
                priority: 2,
                node: (SP_JSX.jsx(ExternalLink, { url: url, openLinkText: openLinkText, children: label }, `raw-link-${key}-${url}`)),
            });
            break;
        }
        for (const game of gameRefs) {
            const index = rest.indexOf(game.name);
            consider({
                index,
                length: game.name.length,
                priority: 1,
                node: (SP_JSX.jsx(GameLink, { appid: game.appid, name: game.name, openStoreText: openStoreText, children: game.name }, `game-${key}-${game.appid}`)),
            });
        }
        if (!best) {
            nodes.push(rest);
            break;
        }
        const chosen = best;
        if (chosen.index > 0)
            nodes.push(rest.slice(0, chosen.index));
        nodes.push(chosen.node);
        if (chosen.link)
            usedLinks.add(chosen.link);
        offset += chosen.index + chosen.length;
        rest = rest.slice(chosen.index + chosen.length);
        key++;
    }
    return nodes;
}
function textHasRichLink(text, games, links) {
    return (textHasGameLink(text, games) ||
        (links || []).some((link) => link.text.trim() && text.includes(link.text.trim())) ||
        /\b(?:https?:\/\/|www\.)[^\s<>"']+/i.test(text));
}
function renderTextWithGameLinks(text, games, openStoreText) {
    const refs = (games || [])
        .filter((game) => /^\d+$/.test(game.appid) && game.name.trim().length >= 2)
        .sort((a, b) => b.name.length - a.name.length);
    if (!text || !refs.length)
        return text;
    const nodes = [];
    let rest = text;
    let key = 0;
    while (rest) {
        let best = null;
        for (const game of refs) {
            const index = rest.indexOf(game.name);
            if (index >= 0 && (!best || index < best.index)) {
                best = { game, index };
            }
        }
        if (!best) {
            nodes.push(rest);
            break;
        }
        if (best.index > 0)
            nodes.push(rest.slice(0, best.index));
        nodes.push(SP_JSX.jsx(GameLink, { appid: best.game.appid, name: best.game.name, openStoreText: openStoreText, children: best.game.name }, `${best.game.appid}-${key++}`));
        rest = rest.slice(best.index + best.game.name.length);
    }
    return nodes;
}
function textHasGameLink(text, games) {
    return (games || []).some((game) => game.name.trim().length >= 2 && text.includes(game.name));
}
function largeImageSrc(src) {
    try {
        const url = new URL(src);
        if (url.searchParams.has("imw"))
            url.searchParams.set("imw", "1920");
        if (url.searchParams.has("imh"))
            url.searchParams.set("imh", "1920");
        if (url.searchParams.has("ima"))
            url.searchParams.set("ima", "fit");
        url.searchParams.delete("letterbox");
        url.searchParams.delete("imcolor");
        return url.toString();
    }
    catch (e) {
        return src;
    }
}
function ImagePopup(props) {
    const [src, setSrc] = SP_REACT.useState(() => largeImageSrc(props.src));
    const [failed, setFailed] = SP_REACT.useState(false);
    const rootRef = SP_REACT.useRef(null);
    SP_REACT.useEffect(() => {
        setSrc(largeImageSrc(props.src));
        setFailed(false);
    }, [props.src]);
    SP_REACT.useEffect(() => {
        const onKeyDown = (event) => {
            if (event.key === "Escape" || event.code === "Escape") {
                event.preventDefault();
                event.stopPropagation();
                props.onClose();
            }
        };
        const onClick = (event) => {
            const target = event.target;
            if (!target?.closest?.(".friend-activity-image-popup .DialogContent")) {
                props.onClose();
            }
        };
        const docs = Array.from(new Set([document, rootRef.current?.ownerDocument].filter(Boolean)));
        docs.forEach((doc) => {
            doc.addEventListener("keydown", onKeyDown, true);
            doc.addEventListener("click", onClick, true);
        });
        return () => {
            docs.forEach((doc) => {
                doc.removeEventListener("keydown", onKeyDown, true);
                doc.removeEventListener("click", onClick, true);
            });
        };
    }, [props.onClose]);
    return (SP_JSX.jsxs(DFL.ModalRoot, { onCancel: () => props.onClose(), modalClassName: "friend-activity-image-popup", children: [SP_JSX.jsx("style", { children: `.friend-activity-image-popup .DialogContent { width: min(1040px, calc(100vw - 64px)) !important; max-width: calc(100vw - 64px) !important; min-width: 0 !important; max-height: calc(100vh - 64px) !important; padding: 16px !important; box-sizing: border-box !important; overflow: hidden !important; } .friend-activity-image-popup .DialogContent_InnerWidth, .friend-activity-image-popup .DialogContent_InnerWidth > form { width: 100% !important; max-width: 100% !important; box-sizing: border-box !important; }` }), SP_JSX.jsx("div", { ref: rootRef, children: SP_JSX.jsxs(DFL.Focusable, { "flow-children": "column", noFocusRing: true, onCancel: () => props.onClose(), style: { width: "100%", maxWidth: "100%", boxSizing: "border-box" }, children: [failed ? (SP_JSX.jsx("div", { role: "img", "aria-label": props.failedText, style: {
                                boxSizing: "border-box",
                                width: "100%",
                                minHeight: "240px",
                                borderRadius: "8px",
                                background: "rgba(255,255,255,0.08)",
                                display: "flex",
                                alignItems: "center",
                                justifyContent: "center",
                                textAlign: "center",
                                padding: "20px",
                                fontSize: "13px",
                                opacity: 0.78,
                            }, children: props.failedText })) : (SP_JSX.jsx("img", { src: src, alt: props.title, onError: () => {
                                if (src !== props.src)
                                    setSrc(props.src);
                                else
                                    setFailed(true);
                            }, style: {
                                boxSizing: "border-box",
                                display: "block",
                                width: "auto",
                                maxWidth: "100%",
                                maxHeight: "calc(100vh - 170px)",
                                margin: "0 auto",
                                objectFit: "contain",
                                borderRadius: "8px",
                                background: "rgba(0,0,0,0.32)",
                            } })), SP_JSX.jsx(DFL.ButtonItem, { layout: "below", onClick: () => props.onClose(), children: props.closeText })] }) })] }));
}
function FeedImage(props) {
    const [failed, setFailed] = SP_REACT.useState(false);
    const [focused, setFocused] = SP_REACT.useState(false);
    const wrapRef = SP_REACT.useRef(null);
    const modalOpen = SP_REACT.useRef(false);
    const lastOpen = SP_REACT.useRef(0);
    SP_REACT.useEffect(() => setFailed(false), [props.src]);
    const openImage = () => {
        if (props.storeAppid) {
            openGameStore(props.storeAppid);
            return;
        }
        if (!props.clickable || failed || modalOpen.current)
            return;
        const now = Date.now();
        if (now - lastOpen.current < 500)
            return;
        lastOpen.current = now;
        const wrap = wrapRef.current;
        const opener = wrap?.firstElementChild ||
            document.activeElement;
        const scrollers = [];
        let node = wrap;
        while (node) {
            if (node.scrollHeight > node.clientHeight || node.scrollWidth > node.clientWidth) {
                scrollers.push({ element: node, top: node.scrollTop, left: node.scrollLeft });
            }
            node = node.parentElement;
        }
        const doc = wrap?.ownerDocument || document;
        if (doc.scrollingElement) {
            const element = doc.scrollingElement;
            if (!scrollers.some((entry) => entry.element === element)) {
                scrollers.push({ element, top: element.scrollTop, left: element.scrollLeft });
            }
        }
        let closed = false;
        let modal = null;
        const restore = () => {
            scrollers.forEach((entry) => {
                entry.element.scrollTop = entry.top;
                entry.element.scrollLeft = entry.left;
            });
            if (opener && opener.isConnected) {
                focusElement(opener, 10);
                scrollers.forEach((entry) => {
                    entry.element.scrollTop = entry.top;
                    entry.element.scrollLeft = entry.left;
                });
            }
        };
        const close = () => {
            if (closed)
                return;
            closed = true;
            modalOpen.current = false;
            try {
                if (modal?.Close)
                    modal.Close();
                else
                    modal?.close?.();
            }
            catch (e) { }
            window.setTimeout(restore, 60);
            window.setTimeout(restore, 280);
        };
        modalOpen.current = true;
        modal = DFL.showModal(SP_JSX.jsx(ImagePopup, { src: props.src, title: props.title, closeText: props.closeText, failedText: props.failedText, onClose: close }));
    };
    const content = failed ? (SP_JSX.jsx("div", { role: "img", "aria-label": props.failedText, style: {
            boxSizing: "border-box",
            width: "100%",
            minHeight: "120px",
            borderRadius: "7px",
            background: "rgba(255,255,255,0.08)",
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            textAlign: "center",
            padding: "16px",
            fontSize: "12px",
            lineHeight: 1.45,
            opacity: 0.72,
        }, children: props.failedText })) : (SP_JSX.jsx("img", { src: props.src, alt: props.title, onError: () => setFailed(true), style: {
            boxSizing: "border-box",
            width: "100%",
            maxHeight: props.artwork ? "380px" : undefined,
            objectFit: props.artwork ? "contain" : undefined,
            background: props.artwork ? "rgba(0,0,0,0.28)" : undefined,
            borderRadius: "7px",
            display: "block",
            pointerEvents: "none",
        } }));
    if ((!props.clickable && !props.storeAppid) || (failed && !props.storeAppid)) {
        return (SP_JSX.jsx(NavBlock, { label: failed ? props.failedText : props.title || props.failedText, style: { marginTop: "10px", padding: "4px" }, children: content }));
    }
    const actionLabel = props.storeAppid
        ? `${props.openStoreText || props.openText}: ${props.storeName || props.title}`
        : `${props.openText}: ${props.title}`;
    return (SP_JSX.jsx("div", { ref: wrapRef, style: { marginTop: "10px" }, children: SP_JSX.jsx(DFL.Focusable, { className: props.storeAppid
                ? "friend-activity-feed-image friend-activity-game-capsule"
                : "friend-activity-feed-image", "data-appid": props.storeAppid || undefined, "data-game-name": props.storeName || undefined, "aria-label": actionLabel, title: actionLabel, noFocusRing: true, onActivate: openImage, onClick: openImage, onFocus: () => setFocused(true), onBlur: () => setFocused(false), style: {
                padding: "4px",
                borderRadius: "8px",
                cursor: "pointer",
                boxShadow: focused ? "0 0 0 2px rgba(255,255,255,0.92)" : "none",
                background: focused ? "rgba(255,255,255,0.05)" : "transparent",
            }, children: content }) }));
}
function DailyRows(props) {
    const statusColor = (status) => status === "in-game"
        ? "#a4d007"
        : status === "online"
            ? "#57cbde"
            : "rgba(255,255,255,0.38)";
    return (SP_JSX.jsxs("div", { children: [SP_JSX.jsx("div", { style: {
                    fontSize: "14px",
                    fontWeight: 700,
                    lineHeight: 1.3,
                    marginBottom: "4px",
                }, children: props.t.daily }), props.entries.map((entry, index) => {
                const hasInteractive = Boolean(entry.profileUrl) ||
                    entry.segments.some((segment) => segment.appid || segment.profileUrl);
                const rowStyle = {
                    display: "flex",
                    gap: "9px",
                    alignItems: "flex-start",
                    marginTop: index === 0 ? "8px" : "13px",
                    padding: "4px",
                };
                const row = (SP_JSX.jsxs(SP_JSX.Fragment, { children: [SP_JSX.jsx(ProfileLink, { url: entry.profileUrl, name: entry.author, openProfileText: props.t.openProfile, style: { padding: "2px", margin: "-2px", flexShrink: 0 }, children: SP_JSX.jsx("div", { style: {
                                    borderRadius: "4px",
                                    boxShadow: `0 0 0 2px ${statusColor(entry.status)}`,
                                    flexShrink: 0,
                                    lineHeight: 0,
                                }, children: SP_JSX.jsx(Avatar, { src: entry.avatar, name: entry.author, size: 32 }) }) }), SP_JSX.jsxs("div", { style: {
                                minWidth: 0,
                                fontSize: "13px",
                                lineHeight: 1.45,
                                color: "rgba(255,255,255,0.58)",
                            }, children: [entry.segments.map((segment, segmentIndex) => segment.appid ? (SP_JSX.jsx(GameLink, { appid: segment.appid, name: segment.text.trim(), openStoreText: props.t.openStore, children: segment.text }, segmentIndex)) : segment.profileUrl ? (SP_JSX.jsx(ProfileLink, { url: segment.profileUrl, name: segment.text.trim(), openProfileText: props.t.openProfile, style: { color: "#ffffff", fontWeight: 600 }, children: segment.text }, segmentIndex)) : (SP_JSX.jsx("span", { style: segment.strong
                                        ? { color: "#ffffff", fontWeight: 600 }
                                        : undefined, children: segment.text }, segmentIndex))), entry.achievements.length ? (SP_JSX.jsx("span", { style: {
                                        display: "inline-flex",
                                        gap: "4px",
                                        marginLeft: "6px",
                                        verticalAlign: "middle",
                                        flexWrap: "wrap",
                                    }, children: entry.achievements.map((achievement, achievementIndex) => (SP_JSX.jsx("img", { src: achievement.src, alt: achievement.title, title: achievement.title, style: {
                                            width: "28px",
                                            height: "28px",
                                            borderRadius: "3px",
                                            objectFit: "cover",
                                            display: "block",
                                            background: "rgba(255,255,255,0.08)",
                                        } }, `${achievement.src}-${achievementIndex}`))) })) : null] })] }));
                return hasInteractive ? (SP_JSX.jsx("div", { style: rowStyle, children: row }, `${entry.author}-${index}`)) : (SP_JSX.jsx(NavBlock, { label: entry.segments.map((segment) => segment.text).join(""), style: rowStyle, children: row }, `${entry.author}-${index}`));
            })] }));
}
const expandedCommentKeys = new Set((() => {
    try {
        const raw = window.localStorage.getItem("friend-activity-expanded-comments");
        const values = raw ? JSON.parse(raw) : [];
        return Array.isArray(values) ? values.filter((v) => typeof v === "string") : [];
    }
    catch (e) {
        return [];
    }
})());
function saveExpandedCommentKeys() {
    try {
        window.localStorage.setItem("friend-activity-expanded-comments", JSON.stringify(Array.from(expandedCommentKeys).slice(-50)));
    }
    catch (e) { }
}
function Card(props) {
    const { item } = props;
    const [showComments, setShowComments] = SP_REACT.useState(() => expandedCommentKeys.has(item.key));
    const [commentText, setCommentText] = SP_REACT.useState("");
    const [comments, setComments] = SP_REACT.useState(item.comments || []);
    const [commentCount, setCommentCount] = SP_REACT.useState(item.commentCount || 0);
    const [commentBusy, setCommentBusy] = SP_REACT.useState(false);
    const [commentMessage, setCommentMessage] = SP_REACT.useState("");
    const [deletingCommentId, setDeletingCommentId] = SP_REACT.useState("");
    const [voted, setVoted] = SP_REACT.useState(Boolean(item.vote?.voted));
    const [voteCount, setVoteCount] = SP_REACT.useState(item.voteCount);
    const [votersText, setVotersText] = SP_REACT.useState(() => initialVotersText(item, props.t));
    const [voteBusy, setVoteBusy] = SP_REACT.useState(false);
    const [voteMessage, setVoteMessage] = SP_REACT.useState("");
    const [deleteBusy, setDeleteBusy] = SP_REACT.useState(false);
    const [deleteMessage, setDeleteMessage] = SP_REACT.useState("");
    const [expanded, setExpanded] = SP_REACT.useState(false);
    const [readFocused, setReadFocused] = SP_REACT.useState(false);
    const lastReadToggle = SP_REACT.useRef(0);
    const toggleRead = () => {
        const now = Date.now();
        if (now - lastReadToggle.current < 350)
            return;
        lastReadToggle.current = now;
        setExpanded((value) => !value);
    };
    SP_REACT.useEffect(() => {
        setVoted(Boolean(item.vote?.voted));
        setVoteCount(item.voteCount);
        setVotersText(initialVotersText(item, props.t));
    }, [item.vote?.voted, item.voteCount, item.voters, item.vote?.kind, props.t]);
    SP_REACT.useEffect(() => {
        setComments(item.comments || []);
        setCommentCount(item.commentCount || 0);
    }, [item.comments, item.commentCount]);
    const activity = activityText(item);
    const daily = item.daily || [];
    const bodyParts = paragraphs(item.body);
    const bodyText = bodyParts.join("\n\n");
    const longBody = bodyText.length > 420;
    const visibleBody = longBody && !expanded
        ? `${bodyText.slice(0, 380).trimEnd()}...`
        : bodyText;
    const games = (item.games || []).filter((game) => /^\d+$/.test(game.appid));
    const headerHasGame = textHasGameLink(activity, games);
    const bodyHasRichLink = textHasRichLink(visibleBody, games, item.links);
    const visibleParagraphs = paragraphs(visibleBody);
    const visibleGameText = `${activity}\n${item.title || ""}\n${visibleBody}`;
    const hiddenGames = games.filter((game) => !game.name || !visibleGameText.includes(game.name));
    const performVote = async (desired) => {
        if (!item.vote || voteBusy)
            return;
        const v = item.vote;
        let action = null;
        if (v.kind === "thread") {
            action = { kind: "vote_thread", id: v.id, voted: desired };
        }
        else if (v.kind === "publishedfile") {
            action = { kind: "vote_publishedfile", id: v.id, voted: desired };
        }
        else if (v.kind === "review") {
            action = { kind: "vote_review", id: v.id, voted: desired };
        }
        else if (v.kind === "announcement") {
            action = {
                kind: "vote_announcement",
                url: v.url,
                id: v.id,
                clan: v.clan,
                voted: desired,
            };
        }
        if (!action) {
            setVoteMessage(props.t.rateFailed);
            return;
        }
        setVoteBusy(true);
        setVoteMessage("");
        try {
            const result = await props.onAction(action, desired ? props.t.rate : props.t.removeRate, null, true);
            if (!result.ok) {
                setVoteMessage(props.t.rateFailed);
                return;
            }
            const nextCount = typeof result.upvotes === "number"
                ? result.upvotes
                : voteCount === null
                    ? null
                    : Math.max(0, voteCount + (desired ? 1 : -1));
            setVoted(desired);
            setVoteCount(nextCount);
            setVotersText(typeof result.voters === "string" && result.voters
                ? result.voters
                : updatedVotersText(item, votersText, desired, nextCount, props.ownerName, props.t));
            setVoteMessage("");
        }
        catch (e) {
            setVoteMessage(props.t.rateFailed);
        }
        finally {
            setVoteBusy(false);
        }
    };
    const vote = (event) => {
        if (!item.vote || voteBusy)
            return;
        void performVote(!voted);
    };
    const sendComment = async () => {
        const text = commentText.trim();
        if (!item.thread || !text || commentBusy)
            return;
        setCommentBusy(true);
        setCommentMessage("");
        try {
            const result = await props.onAction({ kind: "comment", thread: item.thread, text }, props.t.comment, null, true);
            if (!result.ok) {
                setCommentMessage(result.message || props.t.failed);
                return;
            }
            const posted = result.comment || {
                id: `local-${Date.now()}`,
                author: props.ownerName || item.author,
                avatar: "",
                time: props.t.justNow,
                text,
                deleteComment: null,
            };
            setComments((prev) => [
                ...prev.filter((candidate) => !posted.id || candidate.id !== posted.id),
                posted,
            ]);
            setCommentCount(typeof result.totalCount === "number"
                ? result.totalCount
                : commentCount + 1);
            setCommentText("");
            setShowComments(true);
        }
        catch (e) {
            setCommentMessage(props.t.failed);
        }
        finally {
            setCommentBusy(false);
        }
    };
    const deleteComment = (comment) => {
        if (!comment.deleteComment || deletingCommentId)
            return;
        let modal = null;
        const close = () => {
            if (modal)
                modal.Close();
        };
        modal = DFL.showModal(SP_JSX.jsx(DFL.ConfirmModal, { strTitle: props.t.deleteCommentTitle, strDescription: props.t.deleteCommentBody, strOKButtonText: props.t.deleteComment, strCancelButtonText: props.t.close, bDestructiveWarning: true, onCancel: close, onOK: async () => {
                close();
                setDeletingCommentId(comment.deleteComment?.id || comment.id || "busy");
                setCommentMessage("");
                try {
                    const result = await props.onAction({
                        kind: "delete_comment",
                        thread: comment.deleteComment?.thread,
                        id: comment.deleteComment?.id,
                    }, props.t.deleteComment, null, true);
                    if (!result.ok) {
                        setCommentMessage(result.message || props.t.deleteCommentFailed);
                        return;
                    }
                    setComments((prev) => prev.filter((candidate) => candidate.deleteComment?.id !== comment.deleteComment?.id &&
                        candidate.id !== comment.id));
                    setCommentCount(typeof result.totalCount === "number"
                        ? result.totalCount
                        : Math.max(0, commentCount - 1));
                }
                catch (e) {
                    setCommentMessage(props.t.deleteCommentFailed);
                }
                finally {
                    setDeletingCommentId("");
                }
            } }));
    };
    const deleteStatus = () => {
        if (!item.deleteStatus || deleteBusy)
            return;
        let modal = null;
        const close = () => {
            if (modal)
                modal.Close();
        };
        modal = DFL.showModal(SP_JSX.jsx(DFL.ConfirmModal, { strTitle: props.t.deleteStatusTitle, strDescription: props.t.deleteStatusBody, strOKButtonText: props.t.deleteStatus, strCancelButtonText: props.t.close, bDestructiveWarning: true, onCancel: close, onOK: async () => {
                close();
                setDeleteBusy(true);
                setDeleteMessage("");
                try {
                    const result = await props.onDeleteStatus(item);
                    if (!result.ok) {
                        setDeleteMessage(result.message || props.t.deleteStatusFailed);
                    }
                }
                catch (e) {
                    setDeleteMessage(props.t.deleteStatusFailed);
                }
                finally {
                    setDeleteBusy(false);
                }
            } }));
    };
    return (SP_JSX.jsxs(DFL.Focusable, { className: "friend-activity-card", "flow-children": "column", noFocusRing: true, style: {
            background: "rgba(255,255,255,0.06)",
            borderRadius: "10px",
            padding: "12px",
            marginBottom: "12px",
        }, children: [daily.length ? (SP_JSX.jsx(DailyRows, { entries: daily, t: props.t })) : ((() => {
                const header = (SP_JSX.jsxs(SP_JSX.Fragment, { children: [SP_JSX.jsx(ProfileLink, { url: item.profileUrl, name: item.author, openProfileText: props.t.openProfile, style: {
                                display: "inline-flex",
                                padding: "2px",
                                margin: "-2px",
                                flexShrink: 0,
                            }, children: SP_JSX.jsx(Avatar, { src: item.avatar, name: item.author, size: 36 }) }), SP_JSX.jsxs("div", { style: { minWidth: 0, lineHeight: 1.3 }, children: [SP_JSX.jsx(ProfileLink, { url: item.profileUrl, name: item.author, openProfileText: props.t.openProfile, style: {
                                        display: "inline-flex",
                                        fontWeight: 700,
                                        fontSize: "14px",
                                    }, children: item.author }), activity ? (SP_JSX.jsxs("span", { style: { fontSize: "13px", opacity: 0.82 }, children: [" ", renderTextWithGameLinks(activity, games, props.t.openStore)] })) : null] })] }));
                const headerStyle = {
                    display: "flex",
                    gap: "10px",
                    alignItems: "center",
                    padding: "4px",
                };
                return item.profileUrl || headerHasGame ? (SP_JSX.jsx("div", { style: headerStyle, children: header })) : (SP_JSX.jsx(NavBlock, { label: `${item.author} ${activity}`, style: headerStyle, children: header }));
            })()), !daily.length &&
                item.images.map((src, imageIndex) => {
                    const kind = item.imageKinds?.[imageIndex] || "";
                    const clickable = kind === "screenshot" ||
                        kind === "artwork" ||
                        Boolean(item.artwork) ||
                        Boolean(item.screenshot) ||
                        /screenshot|tangkapan layar/i.test(activity);
                    const storeAppid = kind === "game" ? item.imageAppids?.[imageIndex] : undefined;
                    const storeGame = games.find((game) => game.appid === storeAppid);
                    return (SP_JSX.jsx(FeedImage, { src: src, title: storeGame?.name || item.title || activity || item.author, artwork: Boolean(item.artwork) || kind === "artwork", clickable: clickable, failedText: props.t.imageFailed, openText: props.t.openImage, closeText: props.t.close, storeAppid: storeAppid, storeName: storeGame?.name || activity, openStoreText: props.t.openStore }, `${src}-${imageIndex}`));
                }), !daily.length && item.title ? (SP_JSX.jsx(NavBlock, { label: item.title, style: { marginTop: "10px", padding: "4px" }, children: SP_JSX.jsx("div", { style: {
                        fontSize: "15px",
                        fontWeight: 750,
                        lineHeight: 1.4,
                        overflowWrap: "anywhere",
                    }, children: item.title }) })) : null, !daily.length && visibleBody ? (SP_JSX.jsxs(SP_JSX.Fragment, { children: [bodyHasRichLink ? (SP_JSX.jsx("div", { style: { marginTop: "10px", padding: "4px" }, children: visibleParagraphs.map((part, i) => (SP_JSX.jsx("p", { style: {
                                whiteSpace: "pre-wrap",
                                fontSize: "13px",
                                lineHeight: 1.55,
                                opacity: 0.92,
                                margin: i === 0 ? "0" : "10px 0 0",
                            }, children: renderRichText(part, games, item.links, props.t.openStore, props.t.openLink, longBody &&
                                !expanded &&
                                i === visibleParagraphs.length - 1) }, i))) })) : (SP_JSX.jsx(NavBlock, { label: visibleBody.slice(0, 160), style: { marginTop: "10px", padding: "4px" }, children: paragraphs(visibleBody).map((part, i) => (SP_JSX.jsx("p", { style: {
                                whiteSpace: "pre-wrap",
                                fontSize: "13px",
                                lineHeight: 1.55,
                                opacity: 0.92,
                                margin: i === 0 ? "0" : "10px 0 0",
                            }, children: part }, i))) })), longBody ? (SP_JSX.jsx(DFL.Focusable, { "aria-label": expanded ? props.t.close : props.t.readMore, onActivate: toggleRead, onClick: toggleRead, onFocus: () => setReadFocused(true), onBlur: () => setReadFocused(false), style: {
                            boxShadow: readFocused ? "0 0 0 2px #ffffff" : "none",
                            display: "inline-block",
                            marginTop: "8px",
                            padding: "5px 9px",
                            borderRadius: "12px",
                            background: "rgba(255,255,255,0.09)",
                            fontSize: "12px",
                            fontWeight: 700,
                        }, children: expanded ? props.t.close : props.t.readMore })) : null] })) : null, !daily.length && hiddenGames.length ? (SP_JSX.jsx(DFL.Focusable, { "flow-children": "row", noFocusRing: true, style: {
                    display: "flex",
                    flexWrap: "wrap",
                    gap: "8px",
                    marginTop: "10px",
                }, children: hiddenGames.map((game) => (SP_JSX.jsxs(GameLink, { appid: game.appid, name: game.name || game.appid, openStoreText: props.t.openStore, style: {
                        alignItems: "center",
                        gap: "7px",
                        padding: "4px 8px 4px 4px",
                        margin: "0",
                        borderRadius: "8px",
                        background: "rgba(255,255,255,0.07)",
                        textDecoration: "none",
                        fontSize: "12px",
                        lineHeight: 1.35,
                    }, children: [SP_JSX.jsx("img", { src: `https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/${game.appid}/capsule_231x87.jpg`, alt: "", style: {
                                width: "64px",
                                height: "24px",
                                objectFit: "cover",
                                borderRadius: "4px",
                                display: "block",
                                pointerEvents: "none",
                            } }), SP_JSX.jsx("span", { children: game.name || game.appid })] }, game.appid))) })) : null, votersText ? (SP_JSX.jsx(NavBlock, { label: votersText, style: {
                    fontSize: "11px",
                    lineHeight: 1.4,
                    opacity: 0.68,
                    marginTop: "10px",
                    padding: "4px",
                }, children: votersText })) : null, item.vote || item.thread || item.deleteStatus ? (SP_JSX.jsxs(SP_JSX.Fragment, { children: [SP_JSX.jsx("style", { children: `button.friend-activity-rate-active.DialogButton.Secondary[aria-pressed="true"] { background: #1a9fff !important; background-color: #1a9fff !important; color: #ffffff !important; box-shadow: inset 0 0 0 1px rgba(255,255,255,0.55), 0 0 10px rgba(26,159,255,0.45) !important; } button.friend-activity-rate-active.DialogButton.Secondary[aria-pressed="true"]:focus, button.friend-activity-rate-active.DialogButton.Secondary[aria-pressed="true"]:focus-visible, button.friend-activity-rate-active.DialogButton.Secondary[aria-pressed="true"].gpfocus { background: #1a9fff !important; background-color: #1a9fff !important; color: #ffffff !important; box-shadow: 0 0 0 2px #ffffff, 0 0 10px rgba(26,159,255,0.45) !important; }` }), SP_JSX.jsxs(DFL.Focusable, { "flow-children": "row", noFocusRing: true, style: {
                            display: "flex",
                            gap: "8px",
                            alignItems: "center",
                            marginTop: "12px",
                        }, children: [item.vote ? (SP_JSX.jsxs(IconAction, { label: voted ? props.t.removeRate : props.t.rate, onClick: vote, disabled: voteBusy, active: voted, rate: true, className: voted ? "friend-activity-rate-active" : "friend-activity-rate", children: [SP_JSX.jsx(FaThumbsUp, { size: 16 }), voteCount !== null ? SP_JSX.jsx("span", { children: voteCount }) : null] })) : null, item.thread ? (SP_JSX.jsxs(IconAction, { label: showComments
                                    ? props.t.hideComments
                                    : `${props.t.comments}, ${commentCount}`, onClick: () => {
                                    const next = !showComments;
                                    if (next)
                                        expandedCommentKeys.add(item.key);
                                    else
                                        expandedCommentKeys.delete(item.key);
                                    saveExpandedCommentKeys();
                                    setShowComments(next);
                                }, active: showComments, children: [SP_JSX.jsx(FaRegComment, { size: 16 }), SP_JSX.jsx("span", { children: commentCount })] })) : null, item.deleteStatus ? (SP_JSX.jsx(IconAction, { label: props.t.deleteStatus, onClick: deleteStatus, disabled: deleteBusy, className: "friend-activity-delete-status", children: SP_JSX.jsx(FaTrashAlt, { size: 15 }) })) : null] })] })) : null, voteMessage ? (SP_JSX.jsx("div", { role: "status", style: { fontSize: "11px", opacity: 0.78, marginTop: "7px" }, children: voteMessage })) : null, deleteMessage ? (SP_JSX.jsx("div", { role: "status", style: { fontSize: "11px", opacity: 0.78, marginTop: "7px" }, children: deleteMessage })) : null, showComments ? (SP_JSX.jsxs("div", { style: { marginTop: "12px" }, children: [comments.map((c, i) => (SP_JSX.jsxs("div", { style: {
                            display: "flex",
                            gap: "8px",
                            marginBottom: "12px",
                            fontSize: "12px",
                            padding: "4px",
                        }, children: [SP_JSX.jsx(ProfileLink, { url: c.profileUrl, name: c.author, openProfileText: props.t.openProfile, style: {
                                    display: "inline-flex",
                                    padding: "2px",
                                    margin: "-2px",
                                    flexShrink: 0,
                                    alignSelf: "flex-start",
                                }, children: SP_JSX.jsx(Avatar, { src: c.avatar, name: c.author, size: 24 }) }), SP_JSX.jsxs("div", { style: { minWidth: 0, flex: 1 }, children: [SP_JSX.jsxs("div", { style: { fontWeight: 700, lineHeight: 1.35 }, children: [SP_JSX.jsx(ProfileLink, { url: c.profileUrl, name: c.author, openProfileText: props.t.openProfile, style: { display: "inline-flex", fontWeight: 700 }, children: c.author }), " ", SP_JSX.jsx("span", { style: { fontWeight: 400, opacity: 0.65 }, children: c.time })] }), SP_JSX.jsx(NavBlock, { label: `${c.author} ${c.text}`, style: { padding: "2px", margin: "0 -2px" }, children: SP_JSX.jsx("div", { style: {
                                                whiteSpace: "pre-wrap",
                                                lineHeight: 1.45,
                                                marginTop: "2px",
                                            }, children: c.text }) })] }), c.deleteComment ? (SP_JSX.jsx(IconAction, { label: props.t.deleteComment, onClick: () => deleteComment(c), disabled: Boolean(deletingCommentId), compact: true, className: "friend-activity-delete-comment", children: SP_JSX.jsx(FaTrashAlt, { size: 13 }) })) : null] }, c.id || `${c.author}-${i}`))), commentMessage ? (SP_JSX.jsx("div", { role: "status", style: { fontSize: "11px", opacity: 0.78, marginBottom: "8px" }, children: commentMessage })) : null, SP_JSX.jsxs(DFL.Focusable, { "flow-children": "column", noFocusRing: true, style: {
                            display: "flex",
                            flexDirection: "column",
                            gap: "8px",
                            boxSizing: "border-box",
                            width: "100%",
                            padding: "10px",
                            borderRadius: "12px",
                            background: "rgba(255,255,255,0.055)",
                            boxShadow: "inset 0 0 0 1px rgba(255,255,255,0.045)",
                        }, children: [SP_JSX.jsxs("div", { className: "friend-activity-comment-field", style: { minWidth: 0 }, children: [SP_JSX.jsx("style", { children: `.friend-activity-comment-field input, .friend-activity-comment-field input::placeholder { font-family: inherit; font-size: 13px; font-weight: 400; line-height: 1.55; } button.friend-activity-send-comment-button.DialogButton.Secondary { width: fit-content !important; min-width: 0 !important; max-width: fit-content !important; font-family: inherit !important; font-size: 13px !important; font-weight: 700 !important; line-height: 1.55 !important; background: #1a9fff !important; background-color: #1a9fff !important; color: #ffffff !important; box-shadow: inset 0 0 0 1px rgba(255,255,255,0.28), 0 0 10px rgba(26,159,255,0.32) !important; } button.friend-activity-send-comment-button.DialogButton.Secondary span { font-weight: 700 !important; color: #ffffff !important; } button.friend-activity-send-comment-button.DialogButton.Secondary:disabled, button.friend-activity-send-comment-button.DialogButton.Secondary.Disabled { background: #1a9fff !important; background-color: #1a9fff !important; color: #ffffff !important; opacity: 0.82 !important; } button.friend-activity-send-comment-button.DialogButton.Secondary:focus, button.friend-activity-send-comment-button.DialogButton.Secondary:focus-visible, button.friend-activity-send-comment-button.DialogButton.Secondary.gpfocus { background: #1a9fff !important; background-color: #1a9fff !important; color: #ffffff !important; box-shadow: 0 0 0 2px #ffffff, 0 0 12px rgba(26,159,255,0.55) !important; }` }), SP_JSX.jsx(DFL.TextField, { "aria-label": props.t.writeComment, placeholder: props.t.writeComment, value: commentText, onChange: (e) => setCommentText(e.target.value) })] }), (() => {
                                const SendCommentButton = DFL.DialogButtonSecondary;
                                return (SP_JSX.jsx(SendCommentButton, { className: "friend-activity-send-comment-button", onClick: sendComment, disabled: !commentText.trim() || commentBusy, style: {
                                        alignSelf: "flex-start",
                                        width: "fit-content",
                                        minWidth: "0",
                                        maxWidth: "fit-content",
                                        height: "40px",
                                        minHeight: "40px",
                                        padding: "10px 12px",
                                        fontFamily: "inherit",
                                        fontSize: "13px",
                                        fontWeight: 700,
                                        lineHeight: 1.55,
                                        background: "#1a9fff",
                                        backgroundColor: "#1a9fff",
                                        color: "#ffffff",
                                        opacity: !commentText.trim() || commentBusy ? 0.82 : 1,
                                    }, children: SP_JSX.jsx("span", { style: {
                                            fontFamily: "inherit",
                                            fontSize: "13px",
                                            fontWeight: 700,
                                            lineHeight: 1.55,
                                        }, children: props.t.sendComment }) }));
                            })()] })] })) : null] }));
}
function Content(props = {}) {
    const [items, setItems] = SP_REACT.useState([]);
    const [next, setNext] = SP_REACT.useState(null);
    const [loadingOlder, setLoadingOlder] = SP_REACT.useState(false);
    const pendingLoadSnapshot = SP_REACT.useRef(null);
    const [apps, setApps] = SP_REACT.useState([]);
    const [settings, setSettingsState] = SP_REACT.useState(currentSettings);
    const t = STR[resolvedLanguage(settings)] || STR.id;
    const [status, setStatus] = SP_REACT.useState("");
    const [loading, setLoading] = SP_REACT.useState(false);
    const [statusText, setStatusText] = SP_REACT.useState("");
    const [postingStatus, setPostingStatus] = SP_REACT.useState(false);
    const [tagApp, setTagApp] = SP_REACT.useState(currentTagSelection?.appid || "0");
    const [selectedTag, setSelectedTag] = SP_REACT.useState(currentTagSelection);
    const tagModalOpen = SP_REACT.useRef(false);
    const [ownerAvatar, setOwnerAvatar] = SP_REACT.useState("");
    const [ownerName, setOwnerName] = SP_REACT.useState("");
    const [ownerProfileUrl, setOwnerProfileUrl] = SP_REACT.useState("");
    const [showSettings, setShowSettings] = SP_REACT.useState(false);
    const [qamColumn, setQamColumn] = SP_REACT.useState(qamColumnState);
    const qamMigrated = SP_REACT.useRef(false);
    const mounted = SP_REACT.useRef(true);
    const homeRootRef = SP_REACT.useRef(null);
    const langRef = SP_REACT.useRef(resolvedLanguage(settings));
    langRef.current = resolvedLanguage(settings);
    SP_REACT.useEffect(() => {
        const timer = window.setInterval(restorePendingProfile, 350);
        return () => window.clearInterval(timer);
    }, []);
    SP_REACT.useEffect(() => {
        if (showSettings)
            return;
        const token = props.qam ? "qam" : "decky";
        let backendActive = false;
        let frame = 0;
        let lastFrame = performance.now();
        const rootVisible = () => {
            const root = homeRootRef.current;
            if (!root || !root.isConnected)
                return false;
            const rect = root.getBoundingClientRect();
            if (rect.width <= 0 || rect.height <= 0)
                return false;
            const doc = root.ownerDocument;
            if (doc.querySelector(".friend-activity-tag-popup, .friend-activity-image-popup")) {
                return false;
            }
            const style = doc.defaultView?.getComputedStyle(root);
            return style?.display !== "none" && style?.visibility !== "hidden";
        };
        const syncVisibility = () => {
            const visible = rootVisible();
            analogHomeVisibility.set(token, visible);
            if (visible !== backendActive) {
                backendActive = visible;
                setAnalogScrollActive(token, visible).catch(() => { });
            }
            return visible;
        };
        const findScroller = () => {
            const root = homeRootRef.current;
            if (!root)
                return null;
            let node = root.parentElement;
            while (node) {
                const style = node.ownerDocument.defaultView?.getComputedStyle(node);
                if (node.scrollHeight > node.clientHeight + 20 &&
                    (style?.overflowY === "auto" ||
                        style?.overflowY === "scroll" ||
                        style?.overflowY === "overlay")) {
                    return node;
                }
                node = node.parentElement;
            }
            return root.ownerDocument.scrollingElement;
        };
        const tick = (now) => {
            const dt = Math.min(50, Math.max(0, now - lastFrame));
            lastFrame = now;
            if (syncVisibility() && analogStateFresh()) {
                const left = analogScrollState.leftY;
                const right = analogScrollState.rightY;
                const value = Math.abs(left) >= Math.abs(right) ? left : right;
                const magnitude = Math.abs(value);
                if (magnitude > 0.18) {
                    const scaled = Math.min(1, (magnitude - 0.18) / 0.82);
                    const speed = 180 + 2200 * Math.pow(scaled, 1.35);
                    const scroller = findScroller();
                    if (scroller) {
                        const before = scroller.scrollTop;
                        scroller.scrollTop += Math.sign(value) * speed * (dt / 1000);
                        const root = homeRootRef.current;
                        if (root) {
                            root.dataset.analogLeftY = String(left);
                            root.dataset.analogRightY = String(right);
                            root.dataset.analogScrollTop = String(scroller.scrollTop);
                            root.dataset.analogScrollDelta = String(scroller.scrollTop - before);
                        }
                    }
                }
            }
            frame = requestAnimationFrame(tick);
        };
        syncVisibility();
        const visibilityTimer = window.setInterval(syncVisibility, 250);
        frame = requestAnimationFrame(tick);
        return () => {
            window.clearInterval(visibilityTimer);
            cancelAnimationFrame(frame);
            analogHomeVisibility.set(token, false);
            if (backendActive)
                setAnalogScrollActive(token, false).catch(() => { });
        };
    }, [props.qam, showSettings]);
    const load = SP_REACT.useCallback(async (start, append, depth = 0) => {
        setLoading(true);
        ensureHiddenView();
        let result = { ok: false };
        for (let attempt = 0; attempt < 8; attempt++) {
            try {
                result = await getFeed(start, langRef.current);
            }
            catch (e) {
                result = { ok: false, message: String(e) };
            }
            if (result.ok)
                break;
            await sleep(1500);
        }
        if (!mounted.current)
            return false;
        setLoading(false);
        if (!result.ok) {
            setStatus(result.message || "Feed belum bisa dibaca");
            return false;
        }
        const fresh = result.items || [];
        if (!fresh.length && result.next && depth < 3) {
            return load(result.next, append, depth + 1);
        }
        setItems((prev) => {
            if (!append)
                return fresh;
            const seen = new Set(prev.map((i) => i.key));
            return [...prev, ...fresh.filter((i) => !seen.has(i.key))];
        });
        setNext(result.next || null);
        if (result.apps && result.apps.length)
            setApps(result.apps);
        if (result.ownerAvatar)
            setOwnerAvatar(result.ownerAvatar);
        if (result.ownerName)
            setOwnerName(result.ownerName);
        if (result.ownerProfileUrl)
            setOwnerProfileUrl(result.ownerProfileUrl);
        setStatus(fresh.length ? "" : (STR[langRef.current] || STR.id).noActivity);
        return true;
    }, []);
    const captureLoadOlderSnapshot = (event) => {
        try {
            const element = event.currentTarget;
            let scroller = element.parentElement;
            while (scroller) {
                const style = window.getComputedStyle(scroller);
                if (scroller.scrollHeight > scroller.clientHeight &&
                    (style.overflowY === "auto" ||
                        style.overflowY === "scroll" ||
                        style.overflowY === "overlay")) {
                    break;
                }
                scroller = scroller.parentElement;
            }
            const button = element.querySelector("button");
            pendingLoadSnapshot.current = {
                doc: element.ownerDocument,
                scroller,
                top: (button || element).getBoundingClientRect().top,
            };
        }
        catch (e) {
            pendingLoadSnapshot.current = null;
        }
    };
    const restoreLoadedOlderFocus = SP_REACT.useCallback((snapshot, beforeCount) => {
        const restore = (force = false) => {
            try {
                const ownerDocument = snapshot?.doc || document;
                const cards = Array.from(ownerDocument.querySelectorAll(".friend-activity-card")).filter((element) => {
                    const rect = element.getBoundingClientRect();
                    return rect.width > 0 && rect.height > 0;
                });
                const card = cards[beforeCount] || cards[cards.length - 1];
                const loadButton = Array.from(ownerDocument.querySelectorAll(".friend-activity-load-older-button button")).find((element) => {
                    const rect = element.getBoundingClientRect();
                    return rect.width > 0 && rect.height > 0;
                });
                const target = cards.length > beforeCount && card
                    ? (Array.from(card.querySelectorAll("[aria-label]")).find((element) => {
                        const rect = element.getBoundingClientRect();
                        return rect.width > 0 && rect.height > 0;
                    }) || card)
                    : loadButton || card;
                if (!target)
                    return;
                if (!force) {
                    const active = ownerDocument.activeElement;
                    const activeRect = active?.getBoundingClientRect();
                    const activeVisible = Boolean(activeRect && activeRect.width > 0 && activeRect.height > 0);
                    const activeIsLoadButton = Boolean(active?.closest(".friend-activity-load-older-button"));
                    if (activeVisible &&
                        active !== target &&
                        !activeIsLoadButton &&
                        active?.classList.contains("gpfocus")) {
                        return;
                    }
                }
                focusElement(target, 10);
                if (snapshot?.scroller?.isConnected) {
                    const anchor = cards.length > beforeCount && card ? card : target;
                    const delta = anchor.getBoundingClientRect().top - snapshot.top;
                    if (Math.abs(delta) > 0.5)
                        snapshot.scroller.scrollTop += delta;
                }
            }
            catch (e) { }
        };
        requestAnimationFrame(() => requestAnimationFrame(() => restore(true)));
        window.setTimeout(() => restore(true), 150);
        window.setTimeout(() => restore(false), 450);
        window.setTimeout(() => restore(false), 900);
    }, []);
    const loadOlder = async () => {
        if (!next || loading || loadingOlder)
            return;
        const snapshot = pendingLoadSnapshot.current;
        pendingLoadSnapshot.current = null;
        const beforeCount = items.length;
        setLoadingOlder(true);
        try {
            await load(next, true);
        }
        finally {
            if (mounted.current) {
                setLoadingOlder(false);
                restoreLoadedOlderFocus(snapshot, beforeCount);
            }
        }
    };
    SP_REACT.useEffect(() => {
        mounted.current = true;
        (async () => {
            try {
                const saved = await getSettings();
                if (saved) {
                    const normalized = normalizeSettings(saved);
                    langRef.current = resolvedLanguage(normalized);
                    setSettingsState(normalized);
                    applyQamTab(normalized);
                }
            }
            catch (e) { }
            load("", false);
        })();
        const onSettings = (event) => {
            const saved = event.detail;
            if (saved) {
                const normalized = normalizeSettings(saved);
                langRef.current = resolvedLanguage(normalized);
                setSettingsState(normalized);
            }
        };
        const onToggleSettings = () => {
            setShowSettings((value) => !value);
        };
        const onTagSelection = (event) => {
            const app = (event.detail || null);
            setSelectedTag(app);
            setTagApp(app?.appid || "0");
            setTagLogoFailedApp("");
        };
        window.addEventListener("friend-activity-settings", onSettings);
        window.addEventListener("friend-activity-toggle-settings", onToggleSettings);
        window.addEventListener("friend-activity-tag-selection", onTagSelection);
        return () => {
            mounted.current = false;
            window.removeEventListener("friend-activity-settings", onSettings);
            window.removeEventListener("friend-activity-toggle-settings", onToggleSettings);
            window.removeEventListener("friend-activity-tag-selection", onTagSelection);
        };
    }, [load]);
    SP_REACT.useEffect(() => {
        window.dispatchEvent(new CustomEvent("friend-activity-settings-open", {
            detail: { open: showSettings, variant: props.qam ? "qam" : "decky" },
        }));
    }, [showSettings, props.qam]);
    SP_REACT.useEffect(() => {
        const onQamColumn = (event) => {
            if (event.detail && Array.isArray(event.detail.tabs)) {
                setQamColumn(event.detail);
            }
        };
        window.addEventListener("friend-activity-qam-column", onQamColumn);
        return () => window.removeEventListener("friend-activity-qam-column", onQamColumn);
    }, []);
    const updateSettings = async (inputSettings) => {
        const nextSettings = normalizeSettings(inputSettings);
        const langChanged = resolvedLanguage(nextSettings) !== resolvedLanguage(settings);
        setSettingsState(nextSettings);
        langRef.current = resolvedLanguage(nextSettings);
        applyQamTab(nextSettings);
        window.dispatchEvent(new CustomEvent("friend-activity-settings", { detail: nextSettings }));
        try {
            const saved = await setSettings(nextSettings);
            if (saved) {
                const normalized = normalizeSettings(saved);
                setSettingsState(normalized);
                langRef.current = resolvedLanguage(normalized);
                applyQamTab(normalized);
                window.dispatchEvent(new CustomEvent("friend-activity-settings", { detail: normalized }));
            }
        }
        catch (e) { }
        if (langChanged)
            load("", false);
    };
    SP_REACT.useEffect(() => {
        if (qamMigrated.current ||
            !settings.qamTab ||
            !isLegacyQamPosition(settings.qamPosition) ||
            !qamColumn.tabs.length ||
            qamColumn.ownIndex < 0) {
            return;
        }
        qamMigrated.current = true;
        updateSettings({
            ...settings,
            qamPosition: qamPositionAt(qamColumn.tabs, qamColumn.ownIndex),
        });
    }, [qamColumn, settings]);
    const onAction = SP_REACT.useCallback(async (action, label, successMessage, quietFailure) => {
        ensureHiddenView();
        const strings = STR[langRef.current] || STR.id;
        try {
            const result = await doAction(action);
            if (result.ok) {
                if (successMessage !== null) {
                    setStatus(successMessage || `${label} ${strings.sent}`);
                }
                return result;
            }
            if (!quietFailure) {
                setStatus(result.message || `${label} ${strings.failed}`);
            }
            return result;
        }
        catch (e) {
            if (!quietFailure) {
                setStatus(`${label} ${strings.failed}, ${String(e)}`);
            }
            return { ok: false, message: String(e) };
        }
    }, []);
    const postStatus = async () => {
        const text = statusText.trim();
        if (!text || postingStatus)
            return;
        setPostingStatus(true);
        try {
            const result = await onAction({
                kind: "status",
                text,
                appid: tagApp,
                language: resolvedLanguage(settings),
            }, t.status, null);
            if (!result.ok)
                return;
            setStatusText("");
            publishTagSelection(null);
            if (result.item) {
                const posted = result.item;
                setItems((prev) => [
                    posted,
                    ...prev.filter((item) => item.key !== posted.key &&
                        (!posted.thread || item.thread !== posted.thread)),
                ]);
                setStatus("");
            }
            else {
                setStatus(t.statusPendingFeed);
                load("", false);
            }
        }
        finally {
            if (mounted.current)
                setPostingStatus(false);
        }
    };
    const deleteStatus = async (item) => {
        if (!item.deleteStatus) {
            return { ok: false, message: t.deleteStatusFailed };
        }
        const result = await onAction({
            kind: "delete_status",
            postid: item.deleteStatus.postid,
            url: item.deleteStatus.url,
        }, t.deleteStatus, null, true);
        if (result.ok) {
            setItems((prev) => prev.filter((candidate) => candidate.key !== item.key &&
                candidate.deleteStatus?.postid !== item.deleteStatus?.postid));
            setStatus("");
        }
        return result;
    };
    const openTagMenu = (event) => {
        if (tagModalOpen.current &&
            document.querySelector(".friend-activity-tag-popup")) {
            return;
        }
        tagModalOpen.current = true;
        let modal = null;
        const close = () => {
            tagModalOpen.current = false;
            if (modal)
                modal.Close();
        };
        modal = DFL.showModal(SP_JSX.jsx(TagSearchModal, { apps: apps, selectedAppid: tagApp, language: resolvedLanguage(settings), t: t, onSelect: (app) => {
                publishTagSelection(app);
            }, onClose: close }), undefined, {
            strTitle: t.tagGame,
            fnOnClose: () => {
                tagModalOpen.current = false;
            },
        });
    };
    const qamTabs = qamColumn.tabs.length ? qamColumn.tabs : fallbackQamColumn();
    const qamOwnIndex = qamPositionIndex(qamTabs, settings.qamPosition, qamColumn.ownIndex);
    const moveQamTab = (index) => {
        const nextIndex = Math.max(0, Math.min(qamTabs.length, index));
        if (nextIndex === qamOwnIndex)
            return;
        updateSettings({
            ...settings,
            qamPosition: qamPositionAt(qamTabs, nextIndex),
        });
    };
    const qamTabName = (tab) => {
        const known = {
            0: t.tabNotifications,
            1: t.tabRemotePlay,
            2: t.tabVoiceChat,
            3: t.tabFriends,
            4: t.tabQuickSettings,
            5: t.tabPerformance,
            6: t.tabHelp,
            7: t.tabSoundtracks,
            999: "Decky",
            4474965: "DeckyHub",
            5198407: "ORIGAMI",
        };
        return known[tab.key] || tab.title || t.tabPlugin;
    };
    const qamRowStyle = {
        display: "flex",
        alignItems: "center",
        gap: "10px",
        boxSizing: "border-box",
        width: "100%",
        minHeight: "38px",
        padding: "6px 8px 6px 12px",
        borderRadius: "7px",
        background: "rgba(255,255,255,0.055)",
        boxShadow: "inset 0 0 0 1px rgba(255,255,255,0.045)",
        color: "rgba(255,255,255,0.82)",
        fontSize: "13px",
        lineHeight: "18px",
    };
    const renderQamRow = (tab, number) => (SP_JSX.jsxs("div", { style: qamRowStyle, children: [SP_JSX.jsx("span", { style: {
                    width: "18px",
                    flexShrink: 0,
                    color: "rgba(255,255,255,0.48)",
                    fontSize: "12px",
                }, children: number }), SP_JSX.jsx("span", { style: {
                    flex: 1,
                    minWidth: 0,
                    overflow: "hidden",
                    textOverflow: "ellipsis",
                    whiteSpace: "nowrap",
                }, children: qamTabName(tab) })] }, tab.key));
    if (showSettings) {
        return (SP_JSX.jsx(DFL.Focusable, { className: props.qam
                ? "friend-activity-settings-qam"
                : "friend-activity-settings-decky", "flow-children": "column", noFocusRing: true, onCancel: () => setShowSettings(false), style: {
                width: "100%",
                marginTop: props.qam ? "0" : "-16px",
            }, children: SP_JSX.jsxs(DFL.PanelSection, { children: [SP_JSX.jsx(DFL.PanelSectionRow, { children: SP_JSX.jsxs(DFL.Focusable, { className: "friend-activity-language-row", "flow-children": "row", noFocusRing: true, ...{
                                onMoveUp: (_event, node) => focusFriendElement(".friend-activity-settings-gear", 9, node),
                            }, style: { width: "100%" }, children: [SP_JSX.jsx("style", { children: `.friend-activity-language-row > div > div:first-child { width: 76px !important; min-width: 76px !important; flex: 0 0 76px !important; } .friend-activity-language-row > div > div:last-child { flex: 1 1 auto !important; min-width: 0 !important; } .friend-activity-language-row .DialogDropDown_CurrentDisplay { width: auto !important; min-width: 0 !important; font-size: 12px !important; line-height: 18px !important; } .friend-activity-language-row button.DialogButton { width: 146px !important; min-width: 146px !important; margin-left: 4px !important; padding-left: 10px !important; padding-right: 10px !important; box-sizing: border-box !important; font-size: 12px !important; }` }), (() => {
                                    const LanguageDropdown = DFL.DropdownItem;
                                    return (SP_JSX.jsx(LanguageDropdown, { label: SP_JSX.jsx("span", { style: { fontSize: "13px", lineHeight: "18px" }, children: t.language }), childrenContainerWidth: "min", rgOptions: [
                                            { data: "system", label: t.systemLanguage },
                                            { data: "id", label: "Indonesia" },
                                            { data: "en", label: "English" },
                                        ], selectedOption: settings.language, renderButtonValue: (element) => (SP_JSX.jsx("span", { style: {
                                                display: "block",
                                                minWidth: "0",
                                                textAlign: "left",
                                            }, children: element })), onMoveUp: (_event, node) => focusFriendElement(".friend-activity-settings-gear", 9, node), onChange: (opt) => updateSettings({
                                            ...settings,
                                            language: opt.data,
                                        }) }));
                                })()] }) }), SP_JSX.jsx(DFL.PanelSectionRow, { children: SP_JSX.jsx(DFL.ToggleField, { label: SP_JSX.jsx("span", { style: { fontSize: "13px", lineHeight: "18px" }, children: t.qamTab }), checked: settings.qamTab, onChange: (value) => updateSettings({ ...settings, qamTab: value }) }) }), settings.qamTab ? (SP_JSX.jsx(DFL.PanelSectionRow, { children: SP_JSX.jsxs(DFL.Focusable, { "flow-children": "column", noFocusRing: true, style: {
                                display: "flex",
                                flexDirection: "column",
                                gap: "6px",
                                width: "100%",
                                padding: "8px 0 2px",
                            }, children: [SP_JSX.jsx("div", { style: {
                                        padding: "0 0 4px",
                                        fontSize: "13px",
                                        lineHeight: "18px",
                                        color: "rgba(255,255,255,0.92)",
                                    }, children: t.qamPosition }), qamTabs
                                    .slice(0, qamOwnIndex)
                                    .map((tab, index) => renderQamRow(tab, index + 1)), SP_JSX.jsxs(DFL.Focusable, { "flow-children": "row", noFocusRing: true, style: {
                                        ...qamRowStyle,
                                        background: "rgba(88,166,255,0.20)",
                                        boxShadow: "inset 0 0 0 1px rgba(88,166,255,0.72)",
                                        color: "#ffffff",
                                        fontWeight: 700,
                                    }, children: [SP_JSX.jsx("span", { style: {
                                                width: "18px",
                                                flexShrink: 0,
                                                color: "#9ecbff",
                                                fontSize: "12px",
                                            }, children: qamOwnIndex + 1 }), SP_JSX.jsx("span", { style: {
                                                flex: 1,
                                                minWidth: 0,
                                                overflow: "hidden",
                                                textOverflow: "ellipsis",
                                                whiteSpace: "nowrap",
                                            }, children: "Friend Activity" }), (() => {
                                            const MoveButton = DFL.DialogButtonSecondary;
                                            const moveStyle = {
                                                width: "34px",
                                                minWidth: "34px",
                                                height: "28px",
                                                minHeight: "28px",
                                                padding: "6px 0",
                                                flexShrink: 0,
                                            };
                                            return (SP_JSX.jsxs(SP_JSX.Fragment, { children: [SP_JSX.jsx(MoveButton, { "aria-label": t.moveUp, title: t.moveUp, disabled: qamOwnIndex === 0, onClick: () => moveQamTab(qamOwnIndex - 1), style: moveStyle, children: SP_JSX.jsx(FaChevronUp, { size: 13, style: { display: "block", margin: "0 auto" } }) }), SP_JSX.jsx(MoveButton, { "aria-label": t.moveDown, title: t.moveDown, disabled: qamOwnIndex === qamTabs.length, onClick: () => moveQamTab(qamOwnIndex + 1), style: moveStyle, children: SP_JSX.jsx(FaChevronDown, { size: 13, style: { display: "block", margin: "0 auto" } }) })] }));
                                        })()] }), qamTabs
                                    .slice(qamOwnIndex)
                                    .map((tab, index) => renderQamRow(tab, qamOwnIndex + index + 2)), SP_JSX.jsx(DFL.Focusable, { "flow-children": "row", noFocusRing: true, style: {
                                        display: "flex",
                                        gap: "8px",
                                        width: "100%",
                                        paddingTop: "4px",
                                    }, children: (() => {
                                        const EdgeButton = DFL.DialogButtonSecondary;
                                        const edgeStyle = {
                                            flex: "1 1 0",
                                            width: "calc(50% - 4px)",
                                            minWidth: 0,
                                            height: "40px",
                                            minHeight: "40px",
                                            padding: "10px 8px",
                                            fontFamily: "inherit",
                                            fontSize: "13px",
                                            fontWeight: 400,
                                            lineHeight: 1.55,
                                        };
                                        return (SP_JSX.jsxs(SP_JSX.Fragment, { children: [SP_JSX.jsx(EdgeButton, { disabled: qamOwnIndex === 0, onClick: () => moveQamTab(0), style: edgeStyle, children: t.toTop }), SP_JSX.jsx(EdgeButton, { disabled: qamOwnIndex === qamTabs.length, onClick: () => moveQamTab(qamTabs.length), style: edgeStyle, children: t.toBottom })] }));
                                    })() })] }) })) : null, SP_JSX.jsx(DFL.PanelSectionRow, { children: SP_JSX.jsxs("div", { style: {
                                width: "100%",
                                padding: "8px 0 2px",
                                textAlign: "center",
                                fontSize: "12px",
                                lineHeight: "16px",
                                color: "rgba(255,255,255,0.55)",
                            }, children: ["Friend Activity v", PLUGIN_VERSION] }) })] }) }));
    }
    return (SP_JSX.jsx("div", { ref: homeRootRef, className: props.qam
            ? "friend-activity-home friend-activity-home-qam"
            : "friend-activity-home friend-activity-home-decky", style: { width: "100%" }, children: SP_JSX.jsxs(DFL.PanelSection, { children: [SP_JSX.jsx(DFL.PanelSectionRow, { children: SP_JSX.jsxs(DFL.Focusable, { "flow-children": "column", noFocusRing: true, style: {
                            display: "flex",
                            flexDirection: "column",
                            gap: "8px",
                            boxSizing: "border-box",
                            width: "100%",
                            margin: props.qam ? "11px 0 12px" : "-7px 0 12px",
                            padding: "10px",
                            borderRadius: "12px",
                            background: "rgba(255,255,255,0.055)",
                            boxShadow: "inset 0 0 0 1px rgba(255,255,255,0.045)",
                        }, children: [SP_JSX.jsxs(DFL.Focusable, { "flow-children": "row", noFocusRing: true, ...{
                                    onMoveUp: (_event, node) => focusFriendElement(".friend-activity-settings-gear", 9, node),
                                }, style: {
                                    display: "flex",
                                    gap: "10px",
                                    alignItems: "flex-start",
                                    width: "100%",
                                }, children: [SP_JSX.jsx(ProfileLink, { url: ownerProfileUrl, name: ownerName || "Steam", openProfileText: t.openProfile, style: {
                                            display: "inline-flex",
                                            padding: "2px",
                                            margin: "-2px",
                                            flexShrink: 0,
                                        }, children: SP_JSX.jsx(Avatar, { src: ownerAvatar, name: ownerName || "?", size: 40 }) }), SP_JSX.jsxs("div", { className: "friend-activity-status-field", style: { flex: 1, minWidth: 0 }, children: [SP_JSX.jsx("style", { children: `.friend-activity-status-field input, .friend-activity-status-field input::placeholder { font-family: inherit; font-size: 13px; font-weight: 400; line-height: 1.55; } button.friend-activity-post-button.DialogButton.Secondary { box-sizing: border-box !important; height: 36px !important; min-height: 36px !important; max-height: 36px !important; padding-top: 0 !important; padding-bottom: 0 !important; font-family: inherit !important; font-size: 13px !important; font-weight: 700 !important; line-height: 1.55 !important; background: #1a9fff !important; background-color: #1a9fff !important; color: #ffffff !important; box-shadow: inset 0 0 0 1px rgba(255,255,255,0.28), 0 0 10px rgba(26,159,255,0.32) !important; } button.friend-activity-post-button.DialogButton.Secondary span { font-weight: 700 !important; color: #ffffff !important; } button.friend-activity-post-button.DialogButton.Secondary:disabled, button.friend-activity-post-button.DialogButton.Secondary.Disabled { background: #1a9fff !important; background-color: #1a9fff !important; color: #ffffff !important; opacity: 0.82 !important; } button.friend-activity-post-button.DialogButton.Secondary:focus, button.friend-activity-post-button.DialogButton.Secondary:focus-visible, button.friend-activity-post-button.DialogButton.Secondary.gpfocus { background: #1a9fff !important; background-color: #1a9fff !important; color: #ffffff !important; box-shadow: 0 0 0 2px #ffffff, 0 0 12px rgba(26,159,255,0.55) !important; } button.friend-activity-tag-logo.DialogButton.Secondary { border-radius: 50% !important; overflow: hidden !important; }` }), (() => {
                                                const StatusField = DFL.TextField;
                                                return (SP_JSX.jsx(StatusField, { placeholder: t.postPlaceholder, value: statusText, onChange: (e) => setStatusText(e.target.value), onMoveUp: (_event, node) => focusFriendElement(".friend-activity-settings-gear", 9, node) }));
                                            })()] })] }), SP_JSX.jsxs(DFL.Focusable, { "flow-children": "row", noFocusRing: true, style: {
                                    display: "flex",
                                    gap: "10px",
                                    alignItems: "center",
                                    width: "100%",
                                }, children: [SP_JSX.jsx("div", { style: { width: "40px", flexShrink: 0 } }), (() => {
                                        const PostButton = DFL.DialogButtonSecondary;
                                        return (SP_JSX.jsx(PostButton, { className: "friend-activity-post-button", onClick: postStatus, disabled: !statusText.trim() || postingStatus, style: {
                                                width: "82px",
                                                minWidth: "82px",
                                                height: "36px",
                                                minHeight: "36px",
                                                maxHeight: "36px",
                                                boxSizing: "border-box",
                                                padding: "0 12px",
                                                flexShrink: 0,
                                                fontFamily: "inherit",
                                                fontSize: "13px",
                                                fontWeight: 700,
                                                lineHeight: 1.55,
                                                background: "#1a9fff",
                                                backgroundColor: "#1a9fff",
                                                color: "#ffffff",
                                                boxShadow: "inset 0 0 0 1px rgba(255,255,255,0.28), 0 0 10px rgba(26,159,255,0.32)",
                                            }, children: SP_JSX.jsx("span", { style: {
                                                    fontFamily: "inherit",
                                                    fontSize: "13px",
                                                    fontWeight: 700,
                                                    lineHeight: 1.55,
                                                    color: "#ffffff",
                                                }, children: t.post }) }));
                                    })(), (() => {
                                        const selectedApp = selectedTag && selectedTag.appid === tagApp
                                            ? selectedTag
                                            : apps.find((app) => app.appid === tagApp);
                                        const showLogo = Boolean(selectedApp);
                                        return (SP_JSX.jsx(IconAction, { label: selectedApp
                                                ? `${t.selectedTag}: ${selectedApp.name}`
                                                : t.addTag, onClick: openTagMenu, active: Boolean(selectedApp), compact: true, image: showLogo, className: showLogo ? "friend-activity-tag-logo" : undefined, children: selectedApp ? (SP_JSX.jsx(SquareGameLogo, { appid: selectedApp.appid, iconUrl: selectedApp.iconUrl, name: selectedApp.name, size: 36, radius: 18 })) : (SP_JSX.jsx(FaTag, { size: 15 })) }));
                                    })(), SP_JSX.jsx(IconAction, { label: t.refresh, onClick: () => load("", false), disabled: loading, compact: true, children: SP_JSX.jsx(FaSyncAlt, { size: 15 }) })] })] }) }), loading && !items.length ? (SP_JSX.jsx(DFL.PanelSectionRow, { children: SP_JSX.jsx("div", { style: { fontSize: "12px", opacity: 0.85 }, children: t.loading }) })) : null, status ? (SP_JSX.jsx(DFL.PanelSectionRow, { children: SP_JSX.jsx("div", { style: { fontSize: "12px", opacity: 0.85 }, children: status }) })) : null, items.map((item) => (SP_JSX.jsx(DFL.PanelSectionRow, { children: SP_JSX.jsx(Card, { item: item, t: t, ownerName: ownerName, onAction: onAction, onDeleteStatus: deleteStatus }) }, item.key))), next ? (SP_JSX.jsx(DFL.PanelSectionRow, { children: SP_JSX.jsxs("div", { className: "friend-activity-load-older-button", onClickCapture: captureLoadOlderSnapshot, style: { width: "100%" }, children: [SP_JSX.jsx("style", { children: `@keyframes friend-activity-load-older-spin { to { transform: rotate(360deg); } } .friend-activity-load-older-spinner { width: 14px; height: 14px; box-sizing: border-box; border-radius: 50%; border: 2px solid rgba(127,127,127,0.38); border-top-color: currentColor; animation: friend-activity-load-older-spin 0.75s linear infinite; flex: 0 0 auto; }` }), SP_JSX.jsx(DFL.ButtonItem, { layout: "below", onClick: loadOlder, children: SP_JSX.jsxs("span", { "aria-label": loadingOlder ? t.loadingOlder : t.loadOlder, "aria-busy": loadingOlder, style: {
                                        display: "inline-flex",
                                        alignItems: "center",
                                        justifyContent: "center",
                                        gap: "9px",
                                        minHeight: "20px",
                                    }, children: [loadingOlder ? (SP_JSX.jsx("span", { className: "friend-activity-load-older-spinner", "aria-hidden": "true" })) : null, SP_JSX.jsx("span", { children: t.loadOlder })] }) })] }) })) : null] }) }));
}
var index = definePlugin(() => {
    ensureHiddenView();
    installAnalogInputPatch();
    const onAnalog = (payload) => updateAnalogScrollState(payload);
    addEventListener("friend-activity-analog", onAnalog);
    const onAnalogTest = (event) => {
        const detail = event?.detail || {};
        updateAnalogScrollState(detail, Number(detail.holdMs) || 0);
    };
    window.addEventListener("friend-activity-analog-test", onAnalogTest);
    getSettings()
        .then((saved) => {
        if (saved)
            applyQamTab(saved);
    })
        .catch(() => applyQamTab(currentSettings));
    let qamRefreshTicks = 0;
    const qamRefreshTimer = window.setInterval(() => {
        qamRefreshTicks += 1;
        refreshMountedQamEntries();
        window.dispatchEvent(new CustomEvent("friend-activity-qam-placement"));
        if (qamRefreshTicks >= 30)
            window.clearInterval(qamRefreshTimer);
    }, 2000);
    return {
        name: "Friend Activity",
        titleView: SP_JSX.jsx(HeaderTitle, { variant: "decky" }),
        content: SP_JSX.jsx(Content, {}, PLUGIN_VERSION),
        icon: SP_JSX.jsx(FaUsers, {}),
        onDismount() {
            window.clearInterval(qamRefreshTimer);
            try {
                tabsHook.removeById(QAM_TAB_ID);
            }
            catch (e) { }
            removeQamOrderPatch();
            removeEventListener("friend-activity-analog", onAnalog);
            window.removeEventListener("friend-activity-analog-test", onAnalogTest);
            removeAnalogInputPatch();
            setAnalogScrollActive("qam", false).catch(() => { });
            setAnalogScrollActive("decky", false).catch(() => { });
            destroyHiddenView();
        },
    };
});

export { index as default };
//# sourceMappingURL=index.js.map
