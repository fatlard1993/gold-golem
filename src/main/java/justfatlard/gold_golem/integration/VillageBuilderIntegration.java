package justfatlard.gold_golem.integration;

import java.lang.reflect.Constructor;
import java.lang.reflect.Method;
import java.lang.reflect.Proxy;
import java.util.List;
import java.util.Map;
import java.util.Set;
import justfatlard.gold_golem.GoldGolems;
import justfatlard.gold_golem.Main;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.Vec3i;
import net.minecraft.resources.Identifier;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.state.BlockState;

/**
 * Village Builder's builders put up a gold golem when their village needs protection: the T of
 * gold with the pumpkin set last, which builds the golem the moment it lands, the same as one a
 * player builds. A gold golem is an iron golem to Village Builder's census, so one built answers
 * the need that asked for it, and a village that loses its golem can be asked for another.
 *
 * <p>Wired by reflection, with no compile-time dependency either way. Against a Village Builder
 * without procedural structures it logs once and offers nothing.
 */
public final class VillageBuilderIntegration {
	private VillageBuilderIntegration() {}

	private static final Identifier ID = Identifier.fromNamespaceAndPath(Main.MOD_ID, "gold_golem");
	/** Four blocks of gold, the price a player pays. The pumpkin is not one of Village Builder's materials. */
	private static final int GOLD_INGOTS = 36;
	private static final int CLEARANCE = 3;
	private static final int UNLIMITED = 0;

	public static void register() {
		try {
			Class<?> api = Class.forName("justfatlard.village_builder.api.VillageBuilderAPI");
			@SuppressWarnings({"unchecked", "rawtypes"})
			Object defense = Enum.valueOf((Class) Class.forName(
				"justfatlard.village_builder.village.VillageNeedsAnalyzer$VillageNeed"), "DEFENSE");
			Constructor<?> requirement = Class.forName(
				"justfatlard.village_builder.building.StructureType$MaterialRequirement")
				.getDeclaredConstructor(Item.class, int.class);
			Constructor<?> buildPlan = Class.forName("justfatlard.village_builder.api.BuildPlan")
				.getDeclaredConstructor(Vec3i.class, Map.class, List.class);
			Class<?> providerType = Class.forName("justfatlard.village_builder.api.BuildPlanProvider");
			Method registerProcedural = api.getMethod("registerProceduralPersistent",
				Identifier.class, String.class, Set.class, List.class, Set.class, int.class,
				String.class, int.class, providerType);

			Object provider = Proxy.newProxyInstance(providerType.getClassLoader(), new Class<?>[]{providerType},
				(proxy, method, args) -> switch (method.getName()) {
					case "generate" -> {
						Direction facing = (Direction) args[4];
						Map<BlockPos, BlockState> blocks = GoldGolems.plan(facing);
						Vec3i size = facing.getClockWise().getAxis() == Direction.Axis.X
							? new Vec3i(3, 3, 1) : new Vec3i(1, 3, 3);
						yield buildPlan.newInstance(size, blocks, List.of());
					}
					case "equals" -> proxy == args[0];
					case "hashCode" -> System.identityHashCode(proxy);
					case "toString" -> ID + " provider";
					default -> throw new UnsupportedOperationException(
						"Village Builder's BuildPlanProvider gained an unexpected method: " + method.getName());
				});

			registerProcedural.invoke(null, ID, "Gold Golem", Set.of(defense),
				List.of(requirement.newInstance(Items.GOLD_INGOT, GOLD_INGOTS)), Set.of(), CLEARANCE,
				null, UNLIMITED, provider);
		} catch (ClassNotFoundException | NoSuchMethodException e) {
			Main.LOGGER.warn("[{}] Village Builder is too old for procedural structures; villages will not build gold golems ({})",
				Main.MOD_ID, e.getMessage());
		} catch (ReflectiveOperationException e) {
			Main.LOGGER.error("[{}] Could not offer gold golems to Village Builder", Main.MOD_ID, e);
		}
	}
}
