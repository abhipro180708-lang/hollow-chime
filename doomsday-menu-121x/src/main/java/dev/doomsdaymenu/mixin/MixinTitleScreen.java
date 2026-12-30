package dev.doomsdaymenu.mixin;

import dev.doomsdaymenu.DoomsdayState;
import dev.doomsdaymenu.client.DoomsdayAudio;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.AbstractWidget;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.components.Renderable;
import net.minecraft.client.gui.components.events.GuiEventListener;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.gui.screens.TitleScreen;
import net.minecraft.client.renderer.RenderPipelines;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

import java.util.ArrayList;
import java.util.List;
import java.util.Random;

@Mixin(TitleScreen.class)
public abstract class MixinTitleScreen extends Screen {
    @Unique
    private static final ResourceLocation BG_TEX = ResourceLocation.fromNamespaceAndPath("doomsdaymenu", "textures/gui/doomsday_bg.png");
    @Unique
    private static final ResourceLocation LOGO_TEX = ResourceLocation.fromNamespaceAndPath("doomsdaymenu", "textures/gui/doomsday_logo.png");
    @Unique
    private static final int EMBER_COUNT = 34;

    @Unique private float[] dmEmberX;
    @Unique private float[] dmEmberY;
    @Unique private float[] dmEmberSpeed;
    @Unique private float[] dmEmberDrift;
    @Unique private int[] dmEmberSize;
    @Unique private boolean[] dmEmberGold;

    @Unique private int dmPanelLeft;
    @Unique private int dmPanelWidth;
    @Unique private int dmLogoY;
    @Unique private int dmLogoW;
    @Unique private int dmLogoH;

    protected MixinTitleScreen(Component title) {
        super(title);
    }

    @Unique
    private void dmEnsureEmbers() {
        if (dmEmberX != null) return;
        Random rng = new Random(1337L);
        dmEmberX = new float[EMBER_COUNT];
        dmEmberY = new float[EMBER_COUNT];
        dmEmberSpeed = new float[EMBER_COUNT];
        dmEmberDrift = new float[EMBER_COUNT];
        dmEmberSize = new int[EMBER_COUNT];
        dmEmberGold = new boolean[EMBER_COUNT];
        for (int i = 0; i < EMBER_COUNT; i++) {
            dmEmberX[i] = rng.nextFloat();
            dmEmberY[i] = rng.nextFloat();
            dmEmberSpeed[i] = 0.014f + rng.nextFloat() * 0.032f;
            dmEmberDrift[i] = rng.nextFloat() * 6.283f;
            dmEmberSize[i] = rng.nextFloat() < 0.28f ? 2 : 1;
            dmEmberGold[i] = rng.nextFloat() < 0.22f;
        }
    }

    @Inject(method = "init", at = @At("TAIL"))
    private void dmOnInit(CallbackInfo ci) {
        dmEnsureEmbers();

        int audioW = 66;
        int themeW = 70;
        int toggleY = 8;
        int audioX = this.width - audioW - 8;
        int themeX = audioX - themeW - 6;

        Button themeBtn = Button.builder(
                Component.literal(DoomsdayState.isThemeEnabled() ? "Theme: ON" : "Theme: OFF"),
                btn -> {
                    DoomsdayState.toggleTheme();
                    if (!DoomsdayState.isThemeEnabled()) {
                        DoomsdayAudio.stop();
                    } else {
                        DoomsdayState.nextSplash();
                    }
                    this.rebuildWidgets();
                }
        ).bounds(themeX, toggleY, themeW, 18).build();

        Button audioBtn = Button.builder(
                Component.literal(DoomsdayState.isAudioEnabled() ? "Audio: ON" : "Audio: OFF"),
                btn -> {
                    DoomsdayState.toggleAudio();
                    btn.setMessage(Component.literal(DoomsdayState.isAudioEnabled() ? "Audio: ON" : "Audio: OFF"));
                    if (!DoomsdayState.isAudioEnabled()) {
                        DoomsdayAudio.stop();
                    }
                }
        ).bounds(audioX, toggleY, audioW, 18).build();

        if (!DoomsdayState.isThemeEnabled()) {
            this.addRenderableWidget(themeBtn);
            this.addRenderableWidget(audioBtn);
            return;
        }

        int rightStart = (int) (this.width * 0.50f);
        int rightSpan = this.width - rightStart - 16;
        dmLogoW = Math.min(276, Math.max(170, rightSpan));
        dmLogoH = (int) (dmLogoW * (240.0f / 1024.0f));
        dmPanelWidth = Math.min(188, Math.max(146, rightSpan - 32));
        dmPanelLeft = rightStart + (rightSpan - dmPanelWidth) / 2;
        dmLogoY = Math.max(32, (int) (this.height * 0.14f));

        List<AbstractWidget> mainWide = new ArrayList<>();
        List<AbstractWidget> mainHalf = new ArrayList<>();
        List<AbstractWidget> tinyIcons = new ArrayList<>();

        for (GuiEventListener child : this.children()) {
            if (!(child instanceof AbstractWidget w)) continue;
            int ww = w.getWidth();
            if (ww >= 150) {
                mainWide.add(w);
            } else if (ww >= 70) {
                mainHalf.add(w);
            } else if (ww <= 28) {
                tinyIcons.add(w);
            }
        }

        int btnY = dmLogoY + dmLogoH + 30;
        int btnH = 20;
        int gap = 5;

        for (AbstractWidget w : mainWide) {
            w.setWidth(dmPanelWidth);
            w.setX(dmPanelLeft);
            w.setY(btnY);
            btnY += btnH + gap;
        }

        btnY += 4;
        int halfGap = 6;
        int halfW = (dmPanelWidth - halfGap) / 2;
        for (int i = 0; i < mainHalf.size(); i++) {
            AbstractWidget w = mainHalf.get(i);
            int col = i % 2;
            int row = i / 2;
            w.setWidth(halfW);
            w.setX(dmPanelLeft + col * (halfW + halfGap));
            w.setY(btnY + row * (btnH + gap));
        }

        int iconRight = this.width - 10;
        int iconY = this.height - 36;
        for (AbstractWidget w : tinyIcons) {
            iconRight -= w.getWidth();
            w.setX(iconRight);
            w.setY(iconY);
            iconRight -= 5;
        }

        this.addRenderableWidget(themeBtn);
        this.addRenderableWidget(audioBtn);
    }

    @Inject(method = "tick", at = @At("TAIL"))
    private void dmOnTick(CallbackInfo ci) {
        DoomsdayAudio.tickMenu();
    }

    @Inject(method = "removed", at = @At("HEAD"))
    private void dmOnRemoved(CallbackInfo ci) {
        DoomsdayAudio.stop();
    }

    @Inject(method = "renderBackground", at = @At("HEAD"), cancellable = true)
    private void dmRenderBackground(GuiGraphics g, int mouseX, int mouseY, float partialTick, CallbackInfo ci) {
        if (!DoomsdayState.isThemeEnabled()) return;
        dmDrawDoomsdayScene(g, mouseX, mouseY);
        ci.cancel();
    }

    @Inject(method = "render", at = @At("HEAD"), cancellable = true)
    private void dmRender(GuiGraphics g, int mouseX, int mouseY, float partialTick, CallbackInfo ci) {
        if (!DoomsdayState.isThemeEnabled()) return;
        dmDrawDoomsdayScene(g, mouseX, mouseY);
        DoomsdayState.setRenderingTitleScreen(true);
        try {
            for (GuiEventListener child : this.children()) {
                if (child instanceof Renderable r) {
                    r.render(g, mouseX, mouseY, partialTick);
                }
            }
        } finally {
            DoomsdayState.setRenderingTitleScreen(false);
        }
        ci.cancel();
    }

    @Unique
    private void dmDrawDoomsdayScene(GuiGraphics g, int mouseX, int mouseY) {
        dmEnsureEmbers();
        double time = System.nanoTime() * 1.0e-9;

        float imgAspect = 1920.0f / 1080.0f;
        float scrAspect = (float) this.width / Math.max(1.0f, this.height);
        float zoom = 1.03f + 0.015f * (float) Math.sin(time * 0.35);

        float uSpan, vSpan;
        if (scrAspect > imgAspect) {
            uSpan = 1.0f / zoom;
            vSpan = (imgAspect / scrAspect) / zoom;
        } else {
            uSpan = (scrAspect / imgAspect) / zoom;
            vSpan = 1.0f / zoom;
        }
        float mx = ((float) mouseX / Math.max(1.0f, this.width)) - 0.5f;
        float my = ((float) mouseY / Math.max(1.0f, this.height)) - 0.5f;
        float u0 = Math.max(0.0f, Math.min(1.0f - uSpan, (1.0f - uSpan) * 0.28f + mx * 0.014f));
        float v0 = Math.max(0.0f, Math.min(1.0f - vSpan, (1.0f - vSpan) * 0.5f + my * 0.012f));

        // 1.21.8+ Mojmap blit with RenderPipelines.GUI_TEXTURED
        g.blit(RenderPipelines.GUI_TEXTURED, BG_TEX, 0, 0,
                u0 * 1920.0f, v0 * 1080.0f,
                this.width, this.height,
                Math.round(uSpan * 1920.0f), Math.round(vSpan * 1080.0f),
                1920, 1080);

        int pulseAlpha = 18 + (int) (10 * Math.sin(time * 1.2));
        int pulseColor = (pulseAlpha << 24) | 0x16C868;
        g.fillGradient((int) (this.width * 0.52f), 0, this.width, this.height, 0x00000000, pulseColor);

        for (int i = 0; i < EMBER_COUNT; i++) {
            float y = (dmEmberY[i] - (float) (time * dmEmberSpeed[i])) % 1.0f;
            if (y < 0.0f) y += 1.0f;
            float x = dmEmberX[i] + 0.012f * (float) Math.sin(time * 0.9 + dmEmberDrift[i]);
            int ex = (int) (x * this.width);
            int ey = (int) (y * this.height);
            int sz = dmEmberSize[i];
            int alpha = (int) ((0.35f + 0.65f * Math.sin(Math.min(1.0f, y) * Math.PI)) * 185);
            int rgb = dmEmberGold[i] ? 0xF5D278 : 0x52FFA0;
            g.fill(ex, ey, ex + sz, ey + sz, (alpha << 24) | rgb);
        }

        int logoX = dmPanelLeft + (dmPanelWidth - dmLogoW) / 2;
        g.blit(RenderPipelines.GUI_TEXTURED, LOGO_TEX, logoX, dmLogoY,
                0.0f, 0.0f, dmLogoW, dmLogoH, 1024, 240, 1024, 240);

        int spAlpha = 195 + (int) (60 * Math.sin(time * 2.2));
        int spColor = (spAlpha << 24) | 0x6AFFAC;
        g.drawCenteredString(this.font, DoomsdayState.getSplash(), dmPanelLeft + dmPanelWidth / 2, dmLogoY + dmLogoH + 10, spColor);

        g.fill(0, this.height - 16, this.width, this.height, 0x66040A08);
        g.drawString(this.font, "Doomsday Menu v1.0.0 • By Apex Abhi", 8, this.height - 12, 0xCC96E4BA);
        String rightTag = "Minecraft 1.21.x • Fabric";
        g.drawString(this.font, rightTag, this.width - this.font.width(rightTag) - 8, this.height - 12, 0xB8A6BEB0);
    }
}
