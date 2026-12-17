import pathlib
import sys

ROOT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".")


def patch(rel, old, new):
    p = ROOT / rel
    s = p.read_text(encoding="utf-8")
    assert s.count(old) == 1, f"anchor problem in {rel}: {old[:60]!r}"
    p.write_text(s.replace(old, new, 1), encoding="utf-8")
    print("patched", rel)


# 1. Layout: remove the search/profile buttons, add one glass "+" button top-right.
xml = "app/src/main/res/layout/app_bar_main.xml"
s = (ROOT / xml).read_text(encoding="utf-8")
start = s.index("    <!-- Floating glass buttons at the top: search and profile. -->")
end = s.index("    </LinearLayout>\n", start) + len("    </LinearLayout>\n")
s = s[:start] + """    <!-- Floating glass button at the top right: create a post. -->
    <com.matrix.prismal.PrismalIconButton
        android:id="@+id/liquid_btn_create"
        android:layout_width="48dp"
        android:layout_height="48dp"
        android:layout_gravity="top|end"
        android:layout_marginTop="6dp"
        android:layout_marginEnd="12dp"
        android:contentDescription="@string/content_description_create_post"
        app:pib_blurRadius="2.5"
        app:pib_iconPadding="12dp"
        app:pib_iconSrc="@drawable/ic_add_day_night_24dp"
        app:pib_iconTint="@color/liquid_glass_icon"
        app:pib_pressScale="0.85" />
""" + s[end:]
(ROOT / xml).write_text(s, encoding="utf-8")
print("patched", xml)

# 2. NavigationWrapper: keep the fixed tabs instead of option-based ones.
nw = "app/src/main/java/ml/docilealligator/infinityforreddit/customviews/NavigationWrapper.java"
patch(nw,
      "    private void rebuildLiquidGlassTabs(int... imageResources) {\n        if (liquidGlassBar == null) {\n",
      "    private boolean liquidGlassFixed;\n\n"
      "    public void useFixedLiquidGlassTabs() {\n        liquidGlassFixed = true;\n    }\n\n"
      "    private void rebuildLiquidGlassTabs(int... imageResources) {\n"
      "        if (liquidGlassBar == null || liquidGlassFixed) {\n")

# 3. MainActivity: fixed bottom tabs, create button, smaller toolbar padding.
ma = "app/src/main/java/ml/docilealligator/infinityforreddit/activities/MainActivity.java"
s_ma = (ROOT / ma).read_text(encoding="utf-8")
start = s_ma.index("        navigationWrapper.attachLiquidGlassBar(findViewById(R.id.liquid_nav_bar));")
end = s_ma.index("        // Track AppBar collapsed/expanded state", start)
s_ma = s_ma[:start] + """        navigationWrapper.attachLiquidGlassBar(findViewById(R.id.liquid_nav_bar));
        navigationWrapper.useFixedLiquidGlassTabs();

        // Fixed bottom bar: Home, Inbox, Profile.
        PrismalTabBar liquidNav = findViewById(R.id.liquid_nav_bar);
        liquidNav.clearTabs();
        liquidNav.addTab(R.drawable.ic_home_day_night_24dp, "");
        liquidNav.addTab(R.drawable.ic_inbox_day_night_24dp, "");
        liquidNav.addTab(R.drawable.ic_user_day_night_24dp, "");
        liquidNav.setOnTabSelectedListener(index -> {
            if (index == 0) {
                binding.includedAppBar.viewPagerMainActivity.setCurrentItem(0, true);
            } else if (index == 1) {
                startActivity(new Intent(this, InboxActivity.class));
            } else {
                Intent intent = new Intent(this, ViewUserDetailActivity.class);
                intent.putExtra(ViewUserDetailActivity.EXTRA_USER_NAME_KEY, accountName);
                startActivity(intent);
            }
            return kotlin.Unit.INSTANCE;
        });

        findViewById(R.id.liquid_btn_create).setOnClickListener(v -> {
            PostTypeBottomSheetFragment postTypeBottomSheetFragment = new PostTypeBottomSheetFragment();
            postTypeBottomSheetFragment.show(getSupportFragmentManager(), postTypeBottomSheetFragment.getTag());
        });

""" + s_ma[end:]
s_ma = s_ma.replace("R.id.liquid_top_actions", "R.id.liquid_btn_create")
s_ma = s_ma.replace("Utils.convertDpToPixel(112,", "Utils.convertDpToPixel(64,")
s_ma = s_ma.replace("import com.matrix.prismal.PrismalIconButton;\n", "import com.matrix.prismal.PrismalTabBar;\n", 1)
(ROOT / ma).write_text(s_ma, encoding="utf-8")
print("patched", ma)

# 4. Text for the new button.
st = "app/src/main/res/values/strings.xml"
t = (ROOT / st).read_text(encoding="utf-8")
if "content_description_create_post" not in t:
    t = t.replace("</resources>",
                  '    <string name="content_description_create_post">Create post</string>\n</resources>', 1)
    (ROOT / st).write_text(t, encoding="utf-8")
print("patched", st)
