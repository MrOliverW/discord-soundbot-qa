from unittest.mock import AsyncMock, MagicMock, PropertyMock, patch
import pytest
import soundBot


def make_message(content: str, is_bot: bool = False, voice_channel=None):
    msg = MagicMock()
    msg.content = content
    msg.channel = MagicMock()
    msg.channel.send = AsyncMock()
    if is_bot:
        msg.author = soundBot.bot.user
    else:
        msg.author = MagicMock()
        if voice_channel is None:
            msg.author.voice = None
        else:
            msg.author.voice = MagicMock()
            msg.author.voice.channel = voice_channel
    return msg


@pytest.fixture(autouse=True)
def reset_bot_state():
    soundBot.not_connected_message_sent = False
    soundBot.voice_ready = False
    with patch.object(type(soundBot.bot), "user", new_callable=PropertyMock) as mock_user:
        mock_user.return_value = MagicMock(name="SoundBotUser")
        yield


@pytest.mark.asyncio
async def test_bb01_valid_lowercase_trigger_plays_audio():
    channel = MagicMock(name="Gaming")
    voice_client = MagicMock()
    voice_client.channel = channel
    voice_client.is_playing.return_value = False

    soundBot.voice_ready = True
    msg = make_message("yes", voice_channel=channel)

    with (
        patch.object(type(soundBot.bot), "voice_clients", new_callable=PropertyMock, return_value=[voice_client]),
        patch("discord.FFmpegPCMAudio"),
        patch("discord.PCMVolumeTransformer") as mock_trans,
    ):
        await soundBot.on_message(msg)

    voice_client.play.assert_called_once()
    assert voice_client.play.call_args[0][0] == mock_trans.return_value
    msg.channel.send.assert_not_awaited()


@pytest.mark.asyncio
async def test_bb02_valid_uppercase_trigger_normalizes_and_plays():
    channel = MagicMock(name="Gaming")
    voice_client = MagicMock()
    voice_client.channel = channel
    voice_client.is_playing.return_value = False

    soundBot.voice_ready = True
    msg = make_message("JEAN RASCZAK", voice_channel=channel)

    with (
        patch.object(type(soundBot.bot), "voice_clients", new_callable=PropertyMock, return_value=[voice_client]),
        patch("discord.FFmpegPCMAudio"),
        patch("discord.PCMVolumeTransformer"),
    ):
        await soundBot.on_message(msg)

    voice_client.play.assert_called_once()
    msg.channel.send.assert_not_awaited()


@pytest.mark.asyncio
async def test_bb03_unmapped_phrase_ignored():
    msg = make_message("not a real command")
    await soundBot.on_message(msg)
    msg.channel.send.assert_not_awaited()


@pytest.mark.asyncio
async def test_bb04_trailing_whitespace_boundary_ignored():
    msg = make_message("yes ")
    await soundBot.on_message(msg)
    msg.channel.send.assert_not_awaited()


@pytest.mark.asyncio
async def test_bb05_bot_self_message_ignored():
    msg = make_message("yes", is_bot=True)
    await soundBot.on_message(msg)
    msg.channel.send.assert_not_awaited()


@pytest.mark.asyncio
async def test_bb06_user_not_in_voice_channel():
    msg = make_message("yes", voice_channel=None)
    await soundBot.on_message(msg)
    msg.channel.send.assert_awaited_once_with(
        "You need to be in a voice channel to use the soundboard!"
    )


@pytest.mark.asyncio
async def test_bb07_bot_not_ready_sends_connecting_notice():
    channel = MagicMock(name="Gaming")
    soundBot.voice_ready = False
    msg = make_message("yes", voice_channel=channel)

    await soundBot.on_message(msg)
    msg.channel.send.assert_awaited_once_with(
        "I'm still connecting to the voice channel. Please wait."
    )


@pytest.mark.asyncio
async def test_bb08_wrong_channel_and_already_playing():
    bot_channel = MagicMock(name="Gaming")
    other_channel = MagicMock(name="Lobby")
    voice_client = MagicMock()
    voice_client.channel = bot_channel

    soundBot.voice_ready = True

    with patch.object(type(soundBot.bot), "voice_clients", new_callable=PropertyMock, return_value=[voice_client]):
        # Case (a): User in different voice channel
        msg_wrong = make_message("yes", voice_channel=other_channel)
        await soundBot.on_message(msg_wrong)
        msg_wrong.channel.send.assert_awaited_once_with("I'm not in your voice channel!")

        # Case (b): Same channel, but audio already playing
        voice_client.is_playing.return_value = True
        msg_busy = make_message("yes", voice_channel=bot_channel)
        with patch("discord.FFmpegPCMAudio"), patch("discord.PCMVolumeTransformer"):
            await soundBot.on_message(msg_busy)
        msg_busy.channel.send.assert_awaited_once_with("Wait for the current sound to finish!")