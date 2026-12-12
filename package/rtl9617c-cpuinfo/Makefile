include $(TOPDIR)/rules.mk

PKG_NAME:=rtl9617c-cpuinfo
PKG_VERSION:=1.0
PKG_RELEASE:=1
PKG_LICENSE:=GPL-2.0

include $(INCLUDE_DIR)/package.mk

define Package/rtl9617c-cpuinfo
  SECTION:=utils
  CATEGORY:=Utilities
  TITLE:=CPU information helper for the LuCI status overview
endef

define Package/rtl9617c-cpuinfo/description
  Provides /sbin/cpuinfo, which LuCI uses to show the CPU model,
  core count, current frequency and temperature in the status overview.
endef

define Build/Prepare
	mkdir -p $(PKG_BUILD_DIR)
endef

define Build/Compile
endef

define Package/rtl9617c-cpuinfo/install
	$(INSTALL_DIR) $(1)/sbin
	$(INSTALL_BIN) ./files/sbin/cpuinfo $(1)/sbin/cpuinfo
endef

$(eval $(call BuildPackage,rtl9617c-cpuinfo))
