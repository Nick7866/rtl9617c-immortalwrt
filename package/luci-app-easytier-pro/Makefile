include $(TOPDIR)/rules.mk

PKG_NAME:=luci-app-easytier-pro
PKG_VERSION:=0.1.0
PKG_RELEASE:=1
PKG_LICENSE:=Apache-2.0
PKG_MAINTAINER:=Local build

include $(INCLUDE_DIR)/package.mk

# 预编译包，禁止 OpenWrt 再次 strip 二进制
RSTRIP:=:

define Package/luci-app-easytier-pro
  SECTION:=luci
  CATEGORY:=LuCI
  SUBMENU:=3. Applications
  TITLE:=EasyTier Pro LuCI app (prebuilt)
  DEPENDS:=+ca-bundle +curl +jsonfilter +kmod-tun +luci-base +ucode +ucode-mod-fs +unzip
endef

define Package/luci-app-easytier-pro/conffiles
/etc/config/easytier-pro
endef

define Build/Prepare
	mkdir -p $(PKG_BUILD_DIR)
	$(CP) ./files/. $(PKG_BUILD_DIR)/
endef

define Build/Compile
endef

define Package/luci-app-easytier-pro/install
	$(CP) ./files/. $(1)/
	chmod 755 \
		$(1)/etc/init.d/easytier-pro \
		$(1)/etc/hotplug.d/net/99-easytier-pro \
		$(1)/etc/uci-defaults/99-easytier-pro \
		$(1)/usr/libexec/easytier-pro-run \
		$(1)/usr/libexec/easytier-pro-connection-change \
		$(1)/usr/libexec/rpcd/luci.easytier-pro \
		$(1)/usr/share/easytier-pro/common.sh \
		$(1)/usr/share/easytier-pro/console.sh \
		$(1)/usr/share/easytier-pro/download.sh \
		$(1)/usr/share/easytier-pro/firewall.sh \
		$(1)/usr/share/easytier-pro/runtime.sh \
		$(1)/usr/lib/easytier-pro/easytier-core \
		$(1)/usr/lib/easytier-pro/easytier-cli
endef

$(eval $(call BuildPackage,luci-app-easytier-pro))
