package dev.doomsdaymenu.mixin;

import dev.doomsdaymenu.DoomsdayState;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.AbstractWidget;
import net.minecraft.network.chat.Component;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(AbstractWidget.class)
public abstract class MixinAbstractWidget {
    @Shadow public boolean visible;
    @Shadow public boolean active;
    @Shadow protected boolean isHovered;
    @Shadow public abstract int getX();
    @Shadow public abstract int getY();
    @Shadow public abstract int getWidth();
    @Shadow public abstract int getHeight();
    @Shadow public abstract Component getMessage();

    @Inject(
            method = "render",
            at = @At(
                    value = "INVOKE",
                    target = "Lnet/minecraft/client/gui/components/AbstractWidget;renderWidget(Lnet/minecraft/client/gui/GuiGraphics;IIF)V"
            ),
            cancellable = true
    )
    private void dmStyleTitleButton(GuiGraphics g, int mouseX, int mouseY, float partialTick, CallbackInfo ci) {
        if (!DoomsdayState.isThemeEnabled() || !DoomsdayState.isRenderingTitleScreen()) return;
        Minecraft mc = Minecraft.getInstance();
        if (!this.visible) {
            ci.cancel();
            return;
        }

        int x = this.getX();
        int y = this.getY();
        int w = this.getWidth();
        int h = this.getHeight();
        boolean hover = this.active && this.isHovered;

        int fill = !this.active ? 0x990A100F : (hover ? 0xD8123624 : 0xC4081210);
        int border = !this.active ? 0x99264638 : (hover ? 0xFF64FFAD : 0xC82EBC6E);
        g.fill(x, y, x + w, y + h, fill);
        g.fill(x, y, x + w, y + 1, border);
        g.fill(x, y + h - 1, x + w, y + h, border);
        g.fill(x, y, x + 1, y + h, border);
        g.fill(x + w - 1, y, x + w, y + h, border);

        if (hover && w >= 40) {
            g.fill(x + 2, y + 3, x + 5, y + h - 3, 0xFF72FFB4);
        }

        int textColor = !this.active ? 0xFF738A7F : (hover ? 0xFFF2FFF8 : 0xFFD9F0E3);
        String label = this.getMessage().getString();
        if (w <= 28) {
            String glyph = label.isEmpty() ? "•" : label.substring(0, 1).toUpperCase();
            g.drawCenteredString(mc.font, glyph, x + w / 2, y + (h - 8) / 2, hover ? 0xFF72FFB4 : textColor);
        } else if (!label.isEmpty()) {
            g.drawCenteredString(mc.font, this.getMessage(), x + w / 2, y + (h - 8) / 2, textColor);
        }
        ci.cancel();
    }
}
