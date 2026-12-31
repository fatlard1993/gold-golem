package justfatlard.gold_golem.gametest;

import justfatlard.gold_golem.GoldGolems;
import justfatlard.pandorical.gametest.CreativePlacing;
import justfatlard.pandorical.gametest.Smoke;
import net.fabricmc.fabric.api.client.gametest.v1.FabricClientGameTest;
import net.fabricmc.fabric.api.client.gametest.v1.context.ClientGameTestContext;
import net.minecraft.world.item.CreativeModeTabs;
import net.minecraft.world.item.Items;

/**
 * This mod loads, its mixins bind, and a world comes up with it installed.
 *
 * <p>Nothing is asserted beyond getting there; {@link GoldGolemBehaviour} holds the golem to the
 * readme.
 */
public final class SmokeTest implements FabricClientGameTest {
	private static final String MOD_ID = "gold-golem-justfatlard";

	@Override
	public void runTest(ClientGameTestContext context) {
		Smoke.run(context, "gold-golem-justfatlard", session -> {
			CreativePlacing.check(session, MOD_ID)
				.after(CreativeModeTabs.SPAWN_EGGS, Items.COPPER_GOLEM_SPAWN_EGG, GoldGolems.SPAWN_EGG)
				.verify();
		});
	}
}
